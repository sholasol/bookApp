from typing import Any, Callable
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi import status

class CustomException(Exception):
    """Base exception class for the application"""
    pass

class InvalidCredentialsException(Exception):
    """Exception raised when credentials are invalid"""
    pass

class InvalidTokenException(Exception):
    """Exception raised when a token is invalid or expired"""
    pass

class RevokedTokenException(Exception):
    """Exception raised when a token has been revoked"""
    pass

class AccessTokenRequiredException(Exception):
    """Exception raised when an access token is required but not provided"""
    pass

class TokenExpiredException(Exception):
    """Exception raised when a token has expired"""
    pass

class RefreshTokenRequiredException(Exception):
    """Exception raised when a refresh token is required but not provided"""
    pass


class UserAlreadyExistsException(Exception):
    """Exception raised when a user already exists"""
    pass


class UserNotFoundException(Exception):
    """Exception raised when a user is not found"""
    pass

class BookNotFoundException(Exception):
    """Exception raised when a book is not found"""
    pass

class InsufficientPermissionsException(Exception):
    """Exception raised when a user does not have sufficient permissions"""
    pass


class UserNotVerifiedException(Exception):
    """Exception raised when a user is not verified"""
    pass



def create_error_handler(status_code: int, initial_detail: Any) -> Callable[[Request, Exception], JSONResponse]:
    async def error_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=status_code,
            content={"detail": initial_detail}
        )
    return error_handler


def register_all_errors(app:FastAPI):
    app.add_exception_handler(BookNotFoundException, create_error_handler(status.HTTP_404_NOT_FOUND, initial_detail={"message": "Book not found", "error_code": "BOOK_NOT_FOUND"}))
    app.add_exception_handler(InsufficientPermissionsException, create_error_handler(status.HTTP_403_FORBIDDEN, initial_detail={"message": "Insufficient permissions", "error_code": "INSUFFICIENT_PERMISSIONS"}))
    app.add_exception_handler(UserNotFoundException, create_error_handler(status.HTTP_404_NOT_FOUND, initial_detail={"message": "User not found", "error_code": "USER_NOT_FOUND"}))
    app.add_exception_handler(UserAlreadyExistsException, create_error_handler(status.HTTP_409_CONFLICT, initial_detail={"message": "User already exists", "error_code": "USER_ALREADY_EXISTS"}))
    app.add_exception_handler(InvalidCredentialsException, create_error_handler(status.HTTP_401_UNAUTHORIZED, initial_detail={"message": "Invalid credentials", "error_code": "INVALID_CREDENTIALS"}))
    app.add_exception_handler(InvalidTokenException, create_error_handler(status.HTTP_401_UNAUTHORIZED, initial_detail={"message": "Invalid token", "error_code": "INVALID_TOKEN"}))
    app.exception_handler(RevokedTokenException)(create_error_handler(status.HTTP_401_UNAUTHORIZED, initial_detail={"message": "Token has been revoked", "error_code": "TOKEN_REVOKED"}))
    app.exception_handler(AccessTokenRequiredException)(create_error_handler(status.HTTP_401_UNAUTHORIZED, initial_detail={"message": "Access token required", "error_code": "ACCESS_TOKEN_REQUIRED"}))
    app.exception_handler(RefreshTokenRequiredException)(create_error_handler(status.HTTP_401_UNAUTHORIZED, initial_detail={"message": "Refresh token required", "error_code": "REFRESH_TOKEN_REQUIRED"}))
    app.exception_handler(TokenExpiredException)(create_error_handler(status.HTTP_401_UNAUTHORIZED, initial_detail={"message": "Token has expired", "error_code": "TOKEN_EXPIRED"}))
    app.exception_handler(UserNotVerifiedException)(create_error_handler(status.HTTP_403_FORBIDDEN, initial_detail={"message": "User is not verified", "error_code": "USER_NOT_VERIFIED"}))
    