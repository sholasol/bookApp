from sqlmodel import SQLModel, Field, Column, Relationship
import sqlalchemy.dialects.postgresql as pg
from datetime import datetime, date
import uuid
from typing import Optional
from src.auth import model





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
    user: Optional["model.User"] = Relationship(back_populates="books")



    def __repr__(self):
        return f"<Book {self.title} by {self.author}>"