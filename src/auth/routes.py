from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status
from .schemas import (
    UserCreate, UserModel, UserLoginModel, UserBooksModel, EmailModel, UserSignUpResponse, 
    PasswordResetRequest, PasswordResetConfirm, UserLoginModel
)

from .service import UserService
from src.db.main import get_session
from sqlmodel.ext.asyncio.session import AsyncSession
from .utils import create_access_token, decode_token, verify_password, create_url_safe_token, decode_url_safe_token, generate_hashed_password   
from datetime import timedelta, datetime
from fastapi.responses import JSONResponse
from .dependencies import RefreshTokenBearer, AccessTokenBearer, get_current_user, RoleChecker
from src.db.redis import add_jti_to_blocklist
from src.errors import InvalidTokenException, UserAlreadyExistsException, UserNotFoundException, InvalidCredentialsException


from src.config import Config
from src.db.main import get_session

from src.celery_tasks import send_email_task



auth_router = APIRouter(prefix="/auth", tags=["auth"])

user_service = UserService()


role_checker = RoleChecker(["admin", "user"])

REFRESH_TOKEN_EXPIRY = timedelta(days=2)


@auth_router.post('/send_email',
responses={
    400: {"description": "Invalid user credentials"},
    422: {"description": "Validation error"}
})
async def send_email(emails:EmailModel):
    emails = emails.email_addresses
    subject = "Welcome to Bookly"
    html = """
    <h1>Welcome to Bookly!</h1>
    <p>We are thrilled to have you on board.</p>
    """
    
    # message = create_message(recipients=emails, subject="Welcome to Bookly", body=html)
    # await mail.send_message(message)
    
    # Use Celery to send email asynchronously
    send_email_task.delay(emails, subject, html)
    
    return JSONResponse(content={"message": "Email sent successfully"})


@auth_router.post("/signup", 
response_model=UserSignUpResponse, 
status_code=status.HTTP_201_CREATED,
responses={
    409: {"description": "User already exists"},
    422: {"description": "Validation error"}
}
)
async def create_user(user_data: UserCreate,bg_tasks: BackgroundTasks, session: AsyncSession = Depends(get_session)):
    email = user_data.email
    
    is_existing = await user_service.user_exists(email, session)

    if is_existing:
        raise UserAlreadyExistsException()

    # Create user
    user = await user_service.create_user(user_data, session)

    token = create_url_safe_token({"email": email})

    #create html template for email
    link = f"{Config.DOMAIN}/api/v1/auth/auth/verify/{token}"

    html = f"""
    <h1>Welcome to Bookly Verification!</h1>
    <p>Verify your email by clicking the link below: or copy the link below and paste it in your browser.</p>
    <a href="{link}">Verify Email</a>
    <p>{link}</p>
    """
    emails = [email]
    subject = "Welcome to Bookly, verify your email"

    send_email_task.delay(emails, subject, html)
    
    return {
        "message": "User account created successfully. Please check your email to verify your account.",
        "user": user
    }


@auth_router.get("/verify/{token}", 
responses={
    200: {"description": "Email verified successfully"},
    400: {"description": "Invalid or expired token"},
    422: {"description": "Validation error"}
}
)
async def verify_email(token: str, session: AsyncSession = Depends(get_session)):
    try:
        payload = decode_url_safe_token(token)
        email = payload.get("email")

        if not email:
            raise InvalidTokenException()
        
        # Update the user's email_verified field in the database
        user = await user_service.get_user_by_email(email, session)
        if not user:
            raise UserNotFoundException()
        
        await user_service.update_user(user, {"is_verified": True}, session)
        
        return JSONResponse(content={"message": "Email verified successfully"}, status_code=200)

    except Exception:
        raise JSONResponse(status_code=400, content={"detail": "Invalid or expired token"})


@auth_router.post("/login",
response_model=UserLoginModel,
responses={
    200: {"description": "Login successful"},
    404: {"description": "User not found"},
    401: {"description": "Invalid credentials"},
    409: {"description": "User not verified"},
    422: {"description": "Validation error"},
    500: {"description": "Internal server error"}
}
)
async def login(login_data: UserLoginModel, session: AsyncSession = Depends(get_session)):
    try:
        email = login_data.email
        password = login_data.password

        user = await user_service.get_user_by_email(email, session)

        if user is None: 
            raise UserNotFoundException()

        if not verify_password(password, user.password):
            raise InvalidCredentialsException()

        access_token = create_access_token(
            user_data = {
                "id": str(user.id),
                "email": user.email,
                "username": user.username,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "role": user.role
            }
        )
        refresh_token = create_access_token(
            user_data = {
                "id": str(user.id),
                "email": user.email,
                "username": user.username,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "role": user.role
            },
            expiry=REFRESH_TOKEN_EXPIRY,
            refresh=True
        )

        return JSONResponse(
            content={
                "access_token": access_token, 
                "refresh_token": refresh_token,
                "message": "Login successful",
                "user": {
                    "id": str(user.id),
                    "email": user.email,
                    "username": user.username,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "role": user.role
                }
            },
            status_code=200
        )

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"message": "Invalid input", "error_code": "INVALID_INPUT"}
        ) 


    


@auth_router.get("/refresh_token", 
responses={
    200: {"description": "Token refreshed successfully"},
    400: {"description": "Invalid request"},
    401: {"description": "Not authenticated"},
    403: {"description": "Invalid token"},
    409: {"description": "Token expired"},
    500: {"description": "Internal server error"}
})
async def get_new_access_token(token_details: dict=Depends(RefreshTokenBearer())):
    expiry_timestamp = token_details["exp"]

    if datetime.fromtimestamp(expiry_timestamp) > datetime.now():
        new_access_token = create_access_token(
            user_data = token_details['user']
        )
        return JSONResponse(
            content={
                "access_token": new_access_token,
                "message": "Token has been refreshed"
            },
            status_code=200
        )
    
    raise InvalidTokenException()


@auth_router.get("/me", response_model=UserBooksModel, 
responses={
    200: {"description": "User data retrieved successfully"},
    400: {"description": "Invalid request"},
    401: {"description": "Not authenticated"},
    403: {"description": "Invalid token"},
    409: {"description": "Token expired"},
    500: {"description": "Internal server error"}
})
async def get_current_user(
    user: dict = Depends(get_current_user), 
    _:bool = Depends(role_checker)
):
    return user


@auth_router.get("/logout", 
responses={
    200: {"description": "Logged out successfully"},
    400: {"description": "Invalid request"},
    401: {"description": "Not authenticated"}
})
async def revoke_token(token_details: dict=Depends(AccessTokenBearer())):
    jti = token_details["jti"]
    await add_jti_to_blocklist(jti)
    return JSONResponse(
        content={
            "message": "Logged out successfully"
        },
        status_code=200
    )


#reset password: passsword reset request, reset link, reset password
@auth_router.post("/password-reset-request")
async def reset_password(email_data: PasswordResetRequest, ):
    email = email_data.email

    token = create_url_safe_token({"email": email})

    #create html template for email
    link = f"{Config.DOMAIN}/api/v1/auth/auth/password-reset/{token}"

    html = f"""
    <h1>Password Reset Request</h1>
    <p>Click the link below to reset your password: or copy the link below and paste it in your browser.</p>
    <a href="{link}">Reset Password</a>
    <p>{link}</p>
    """

    # message = create_message(
    #     recipients=[email], 
    #     subject="Password Reset Request", 
    #     body=html
    # )

    emails = [email]
    subject = "Password Reset Request"
    
    send_email_task.delay(emails, subject, html)
     
    
    return JSONResponse(
        content={
            "message": "Password reset request sent successfully. Please check your email to reset your password."
        },
        status_code=200
    )


@auth_router.post("/password-reset/{token}", 
responses={
    200: {"description": "Password reset successful"},
    400: {"description": "Invalid or expired reset link"},
    404: {"description": "User not found"},
    409: {"description": "Password reset failed"},
    422: {"description": "Validation error"},
    500: {"description": "Internal server error"}
}
)
async def reset_account_password(token: str, passwords:PasswordResetConfirm, session: AsyncSession = Depends(get_session)):

    if passwords.new_password != passwords.confirm_new_password:
        return JSONResponse(
            status_code=400, 
            content={"detail": "Passwords do not match"}
        )

    try:
        
        payload = decode_url_safe_token(token)
        email = payload.get("email")

        if not email:
            return JSONResponse(
                status_code=400, 
                content={"detail": "Invalid token"}
            )
        
        # Update the user's email_verified field in the database
        user = await user_service.get_user_by_email(email, session)
        if not user:
            return JSONResponse(
                status_code=404, 
                content={"detail": "User not found"}
            )
        
        hashed_password = generate_hashed_password(passwords.new_password)
        await user_service.update_user(user, {"password": hashed_password}, session)
        
        return JSONResponse(content={"message": "Password reset successfully"}, status_code=200)

    except Exception:
        # return JSONResponse(status_code=400, content={"detail": "Error resetting password or link expired"})
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "message": "Error resetting password or link expired",
                "error_code": "PASSWORD_RESET_FAILED"
            }
        )


