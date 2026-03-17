import datetime
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select, desc

from .schemas import BookCreate, BookUpdate
from src.db.models import Book
import uuid



class BookService:
    #get all books
    async def get_all_books(self, session: AsyncSession):
        statement = select(Book).order_by(desc(Book.created_at))
        result = await session.exec(statement)
        return result.all()
        
    #get all books by user
    async def get_books_by_user(self, user_id: str, session: AsyncSession):
        statement = select(Book).where(Book.user_id == user_id).order_by(desc(Book.created_at))
        result = await session.exec(statement)
        return result.all()

    #get book by id
    async def get_book(self, book_id: str, session: AsyncSession):
        statement = select(Book).where(Book.id == book_id)
        result = await session.exec(statement)
        book = result.first()
        return book
        # return book if book is not None else None
    
    #create book
    async def create_book(self, data: BookCreate, user_id:str, session: AsyncSession):
        book_data_dict = data.model_dump()
        new_book = Book(**book_data_dict)
        session.add(new_book)

        # new_book.published = datetime.datetime.strptime(book_data_dict["published_date"], "%Y-%m-%d")

        new_book.user_id = user_id

        await session.commit()
        await session.refresh(new_book)
        return new_book
    
    #update book
    async def update_book(self, book_id: str, update_data: BookUpdate, session: AsyncSession):
        book_to_update = await self.get_book(book_id, session) 

        if book_to_update is None:
            return None
        
        update_data_dict = update_data.model_dump(exclude_unset=True)
        for key, value in update_data_dict.items():     
            setattr(book_to_update, key, value)
        
        await session.commit()
        await session.refresh(book_to_update)
        return book_to_update
    
    #delete book
    async def delete_book(self, book_id: str, session: AsyncSession):
        book_to_delete = await self.get_book(book_id, session)
        
        if book_to_delete is None:
            return None
        
        await session.delete(book_to_delete)
        await session.commit()
        return book_to_delete