
from pydantic import BaseModel
import uuid 
from datetime import datetime, date
from typing import Optional, List
from src.reviews.schemas import ReviewModel

class Book(BaseModel):
    id: uuid.UUID
    title: str
    author: str
    publisher: str
    publish_date: date
    page_count: int
    language:str
    year: int
    created_at: datetime
    updated_at: datetime
    model_config = {"extra": "forbid"}

class BookDetailModel(Book):
    reviews: List["ReviewModel"]
    model_config = {"extra": "forbid"}

class BookCreate(BaseModel):
    title: str
    author: str
    publisher: str
    publish_date: date
    page_count: int
    language:str
    year: int
    model_config = {"extra": "forbid"}

class BookUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    publisher: Optional[str] = None
    publish_date: Optional[date] = None
    page_count: Optional[int] = None
    language: Optional[str] = None
    year: Optional[int] = None
    model_config = {"extra": "forbid"}

