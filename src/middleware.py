from fastapi import FastAPI, status
from fastapi.requests import Request
import time
import logging
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

logger = logging.getLogger('uvicorn.access')

logger.disabled = True


def register_middleware(app: FastAPI):
    


    
    @app.middleware("http")
    async def custom_logging(request: Request, call_next):
        start_time = time.time()



        response = await call_next(request)
        process_time = time.time() - start_time

        message = f"{request.client.host}:{request.client.port} -  {request.method} - {request.url} - {response.status_code} completed after {process_time} seconds"

        print(message)

        return response



    app.add_middleware(
        CORSMiddleware, 
        allow_origins=["*"], 
        allow_methods=["*"], 
        allow_headers=["*"], 
        allow_credentials=True
    )


    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["localhost", "127.0.0.1", "testserver"]
    )
   




    # @app.middleware("http")
    # async def authorization(request: Request, call_next):
       
    #     if "Authorization" not in request.headers:
    #         return JSONResponse(
    #             status_code=status.HTTP_401_UNAUTHORIZED, 
    #             content={"detail": "Unauthorized", "resolution": "Please provide a valid authorization header"}
    #         )

    #     response = await call_next(request)
    #     return response

