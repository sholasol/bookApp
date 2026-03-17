from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
import uuid
from typing import List
from src.books.schemas import Book
from src.reviews.schemas import ReviewModel


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=10)
    first_name: str = Field(min_length=1, max_length=20)
    last_name: str = Field(min_length=1, max_length=20)
    email: EmailStr = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=72)

class UserModel(BaseModel):
    id: uuid.UUID
    username: str
    first_name: str
    last_name: str
    email: str
    password: str = Field(exclude=True)
    created_at: datetime
    updated_at: datetime

class UserBooksModel(UserModel):
    books: List[Book]
    reviews: List["ReviewModel"]

class UserSignUpResponse(BaseModel):
    message: str
    user: UserModel


class UserLoginModel(BaseModel):
    email: str
    password: str = Field(exclude=True)


class EmailModel(BaseModel):
    email_addresses: List[str]
    
class PasswordResetRequest(BaseModel):
    email: str

class PasswordResetConfirm(BaseModel):
    new_password: str
    confirm_new_password: str

