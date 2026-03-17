from src.db.models import Review

from src.auth.service import UserService
from src.books.service import BookService
from sqlmodel.ext.asyncio.session import AsyncSession
from .schemas import ReviewCreateModel
from fastapi.exceptions import HTTPException
from fastapi import status


book_service = BookService()

user_service = UserService()

class ReviewService:
    async def create_review(
        self,  
        user_email: str, 
        book_id: str, 
        review_data: ReviewCreateModel, 
        session: AsyncSession
        ):
        try:
            user = await user_service.get_user_by_email(user_email, session)
            book = await book_service.get_book(book_id, session)

            # 1. CHECK FIRST
            if not user or not book:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User or Book not found"
                )
            
            new_review = Review(
                rating=review_data.rating,
                review_text=review_data.review_text,
                user_id=user.id,
                book_id=book.id
            )
            
            session.add(new_review)

            await session.commit()
            await session.refresh(new_review)
            
            return new_review

        except HTTPException as e:
            # Re-raise HTTPExceptions so they aren't swallowed by the 500 error block
            await session.rollback()
            raise e
        except Exception as e:
            # logging.error(f"Error creating review: {str(e)}")
            await session.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Internal Error: {str(e)}" 
            )