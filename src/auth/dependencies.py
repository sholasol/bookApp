from fastapi.security import HTTPBearer
from fastapi import Request
from fastapi.security.http import HTTPAuthorizationCredentials
from .utils import decode_token
from fastapi import HTTPException, status, Depends
from src.db.redis import token_in_blocklist
from src.db.main import get_session
from sqlmodel.ext.asyncio.session import AsyncSession
from .service import UserService
from typing import List
from src.db.models import User
from src.errors import (
    InvalidTokenException, 
    AccessTokenRequiredException,
    RefreshTokenRequiredException,
    RevokedTokenException,
    UserAlreadyExistsException,
    UserNotFoundException,
    BookNotFoundException,
    InsufficientPermissionsException,
    UserNotVerifiedException
)



user_service = UserService()


class TokenBearer(HTTPBearer):
    # initialize token bearer
    def __init__(self, auto_error: bool = True):
        super().__init__(auto_error=auto_error)

    # get token from request
    async def __call__(self, request: Request) -> HTTPAuthorizationCredentials | None:
        creds =  await super().__call__(request)

        token = creds.credentials 

        token_data = decode_token(token)
        
        if not self.token_valid(token):
            raise InvalidTokenException()

        if await token_in_blocklist(token_data["jti"]):
            raise RevokedTokenException()

        if token_data is None:
            raise InvalidTokenException()

        self.verify_token_data(token_data)
        
        return token_data

    # check if token is valid
    def token_valid(self, token: str) -> bool:
        try:
            decode_token(token)
            return True
        except Exception:
            return False

    def verify_token_data(self, token_data: dict):
        raise NotImplementedError("Subclasses must implement this method")

# verify access token
class AccessTokenBearer(TokenBearer):
    
    def verify_token_data(self, token_data: dict) -> None:
        if token_data and token_data['refresh']:
            raise AccessTokenRequiredException()
        return None



# get current user from refresh token
class RefreshTokenBearer(TokenBearer):
    def verify_token_data(self, token_data: dict) -> None:
        if token_data and not token_data['refresh']:
            raise RefreshTokenRequiredException()
        return None

#get current user from access token
async def get_current_user(token_details: dict = Depends(AccessTokenBearer()), 
            session: AsyncSession = Depends(get_session)
        ):
    user_email = token_details["user"]["email"]
    user = await user_service.get_user_by_email(user_email, session)
    return user


#role checker
class RoleChecker:
    def __init__(self, allowed_roles: List[str]):
        self.allowed_roles = allowed_roles
    
    def __call__(self, current_user: User = Depends(get_current_user)):
        if not current_user.is_verified:
            raise UserNotVerifiedException()

        if current_user.role not in self.allowed_roles:
            raise InsufficientPermissionsException()
        return current_user
