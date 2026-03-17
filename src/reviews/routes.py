from fastapi import APIRouter
from fastapi import Depends
from src.db.models import User
from .schemas import ReviewCreateModel
from .service import ReviewService
from src.db.main import get_session
from sqlmodel.ext.asyncio.session import AsyncSession
from src.auth.dependencies import get_current_user

review_router = APIRouter()

@review_router.post("/book/{book_id}", 
responses={
    200: {"description": "Success"},
    400: {"description": "Invalid request"},
    401: {"description": "Not authenticated"},
    404: {"description": "Not found"}
})
async def create_review(
    book_id: str,
    review_data: ReviewCreateModel,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    service = ReviewService()
    
    review = await service.create_review(
        user_email=current_user.email,
        book_id=book_id,
        review_data=review_data,
        session=session
    )
    return review