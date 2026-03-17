from sqlmodel import SQLModel, Field, Column, Relationship
from datetime import datetime
import sqlalchemy.dialects.postgresql as pg
import uuid
from typing import List
from src.books import models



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
    books: List["models.Book"] = Relationship(back_populates="user", sa_relationship_kwargs={"lazy": "selectin"})



    def __repr__(self):
        return f"<User {self.username}>"

    