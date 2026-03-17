from sqlmodel import SQLModel, Field, Column, Relationship
from datetime import datetime, date
import sqlalchemy.dialects.postgresql as pg
import uuid
from typing import Optional, List





"""User Model"""
class User(SQLModel, table=True):
    __tablename__ = "users"
    
    id: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID,
            nullable=False,
            primary_key=True,
            default=uuid.uuid4
        )
    )
    username: str = Field(unique=True)
    first_name: str
    last_name: str
    email: str = Field(unique=True)
    password: str = Field(exclude=True, sa_column=Column(pg.VARCHAR(255), nullable=False))
    role:str = Field(sa_column=Column(pg.VARCHAR(50), nullable=False, server_default="user"))
    is_verified: bool = Field(default=False)
    created_at: datetime= Field(sa_column=Column(pg.TIMESTAMP(timezone=True), default=datetime.now))
    updated_at: datetime= Field(sa_column=Column(pg.TIMESTAMP(timezone=True), default=datetime.now))
    books: List["Book"] = Relationship(back_populates="user", sa_relationship_kwargs={"lazy": "selectin"})
    reviews: List["Review"] = Relationship(back_populates="user", sa_relationship_kwargs={"lazy": "selectin"})



    def __repr__(self):
        return f"<User {self.username}>"



# Book model
class Book(SQLModel, table=True):
    __tablename__ = "books"
    
    id: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID,
            nullable=False,
            primary_key=True,
            default=uuid.uuid4
        )
    )

    title: str
    author: str
    publisher: str
    publish_date: date 
    page_count: int
    language:str
    user_id: Optional[uuid.UUID] = Field(default=None, foreign_key="users.id") #nullable field
    year: int
    created_at: datetime= Field(sa_column=Column(pg.TIMESTAMP(timezone=True), default=datetime.now))
    updated_at: datetime= Field(sa_column=Column(pg.TIMESTAMP(timezone=True), default=datetime.now))
    user: Optional["User"] = Relationship(back_populates="books")
    reviews: List["Review"] = Relationship(back_populates="book", sa_relationship_kwargs={"lazy": "selectin"})



    def __repr__(self):
        return f"<Book {self.title} by {self.author}>"



# Review model
class Review(SQLModel, table=True):
    __tablename__ = "reviews"
    
    id: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID,
            nullable=False,
            primary_key=True,
            default=uuid.uuid4
        )
    )

    rating: int = Field(lt=5)
    review_text:str
    user_id: Optional[uuid.UUID] = Field(default=None, foreign_key="users.id") #nullable field
    book_id: Optional[uuid.UUID] = Field(default=None, foreign_key="books.id") #nullable field
    created_at: datetime= Field(sa_column=Column(pg.TIMESTAMP(timezone=True), default=datetime.now))
    updated_at: datetime= Field(sa_column=Column(pg.TIMESTAMP(timezone=True), default=datetime.now))
    user: Optional["User"] = Relationship(back_populates="reviews")
    book:Optional["Book"] = Relationship(back_populates="reviews")  



    def __repr__(self):
        return f"<Review for book {self.book_id} by user {self.user_id}>"



