from src.db.models import User
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from .schemas import UserCreate
from .utils import generate_hashed_password


class UserService:


    # get user by email
    async def get_user_by_email(self, email: str, session: AsyncSession):
        statement = select(User).where(User.email == email)
        result = await session.exec(statement)

        return result.first()

    # check if user exists
    async def user_exists(self, email: str, session: AsyncSession):
        user = await self.get_user_by_email(email, session)
        
        return True if user is not None else False
    
    # create user
    async def create_user(self, data: UserCreate, session: AsyncSession):
        user_data = data.model_dump()

        new_user = User(**user_data)
        # hash password
        new_user.password = generate_hashed_password(new_user.password)
        # set default role
        new_user.role = "user"

        session.add(new_user)
        await session.commit()
        await session.refresh(new_user)
        return new_user


    # update user
    async def update_user(self, user:User, user_data: dict, session: AsyncSession):

        for key, value in user_data.items():
            setattr(user, key, value)
        
        session.add(user)
        await session.commit()
        await session.refresh(user)
        return user