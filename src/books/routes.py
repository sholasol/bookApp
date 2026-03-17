from fastapi import APIRouter, status, Depends
from fastapi.exceptions import HTTPException
from src.auth.routes import role_checker
from src.books.schemas import Book, BookUpdate, BookCreate, BookDetailModel
from sqlmodel.ext.asyncio.session import AsyncSession
from src.books.service import BookService
from typing import List
from src.db.main import get_session
from src.auth.dependencies import AccessTokenBearer
from src.auth.dependencies import AccessTokenBearer, RoleChecker
from src.errors import InvalidTokenException, BookNotFoundException

book_router = APIRouter()


book_service = BookService()

access_token_bearer = AccessTokenBearer()

role_checker = RoleChecker(["admin", "user"])



# get books
@book_router.get('/', 
response_model=List[Book], 
dependencies=[Depends(role_checker)],
responses={
    200: {"description": "Success"},
    400: {"description": "Invalid request"},
    401: {"description": "Not authenticated"},
    404: {"description": "Not found"}
}
)
async def get_books(session: AsyncSession = Depends(get_session), 
        token_details:dict= Depends(access_token_bearer)
        ):

    # print(user_details) 
    books = await book_service.get_all_books(session)
    return books

# get books by user
@book_router.get('/user/{user_id}', 
response_model=List[Book], 
dependencies=[Depends(role_checker)],
    responses={
    200: {"description": "Success"},
    400: {"description": "Invalid request"},
    401: {"description": "Not authenticated"},
    404: {"description": "Not found"}
}
)
async def get_books_by_user(
    user_id: str, 
    session: AsyncSession = Depends(get_session), 
    token_details:dict= Depends(access_token_bearer)
    ):

    # print(user_details) 
    books = await book_service.get_books_by_user(user_id, session)

    if not books:
        raise BookNotFoundException()
    
    return books


# create book
@book_router.post('/', status_code=status.HTTP_201_CREATED, response_model=Book, dependencies=[Depends(role_checker)])
async def create_book(book_data: BookCreate, session: AsyncSession = Depends(get_session),
        token_details:dict= Depends(access_token_bearer)):

    user_id = token_details.get("user")["id"]

    new_book = await book_service.create_book(book_data, user_id, session)
    return new_book


# get book
@book_router.get('/{book_id}', response_model=BookDetailModel, dependencies=[Depends(role_checker)])
async def get_book(book_id: str, session: AsyncSession = Depends(get_session),
token_details:dict= Depends(access_token_bearer)
):
    book = await book_service.get_book(book_id, session)
    if book:
        return book
    else:
        raise BookNotFoundException()


# update book
@book_router.patch('/{book_id}', response_model=Book, dependencies=[Depends(role_checker)],
responses={
    200: {"description": "Success"},
    400: {"description": "Invalid request"},
    401: {"description": "Not authenticated"},
    404: {"description": "Not found"}
})
async def update_book(book_id:str, book_update_data: BookUpdate, session: AsyncSession = Depends(get_session),
        token_details:dict= Depends(access_token_bearer)):
    updated_book = await book_service.update_book(book_id, book_update_data, session)
    if updated_book:
        return updated_book

    else:
        raise BookNotFoundException()


# delete book
@book_router.delete('/{book_id}', status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(role_checker)], 
responses={
    200: {"description": "Success"},
    400: {"description": "Invalid request"},
    401: {"description": "Not authenticated"},
    404: {"description": "Not found"}
})
async def delete_book(book_id: str, session: AsyncSession = Depends(get_session),
        token_details:dict= Depends(access_token_bearer)):
    deleted_book = await book_service.delete_book(book_id, session)
    if deleted_book:
        return {"message": "Book deleted successfully"}

    else:
        raise BookNotFoundException()

