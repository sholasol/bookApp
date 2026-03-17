from fastapi import FastAPI, status
from fastapi.responses import JSONResponse
from src.books.routes import book_router
from src.auth.routes import auth_router
from src.reviews.routes import review_router

# from contextlib import asynccontextmanager
# from src.db.main import init_db

from .middleware import register_middleware
from .errors import register_all_errors

# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     print(f"Server is starting...")
#     await init_db()
#     register_all_erros(app)
#     yield
   
#     print(f"Server has stopped...")
   

version = "v1"

app = FastAPI(
    title="Bookly API",
    description="A simple API for managing books",
    version=version,
    # lifespan=lifespan
)

@app.exception_handler(500)
async def internal_server_error_handler(request, exc):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"message": "Oops! Something went wrong on our end.", "error_code": "INTERNAL_SERVER_ERROR"}
    )

register_all_errors(app)
register_middleware(app)

app.include_router(book_router, prefix=f"/api/{version}/books", tags=["books"])
app.include_router(auth_router, prefix=f"/api/{version}/auth", tags=["auth"])
app.include_router(review_router, prefix=f"/api/{version}/reviews", tags=["reviews"])

