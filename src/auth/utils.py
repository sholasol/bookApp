import bcrypt
import jwt
from src.config import Config
from datetime import timedelta, datetime, timezone
import uuid
import logging
from src.errors import TokenExpiredException, InvalidTokenException
from itsdangerous import URLSafeTimedSerializer



ACCESS_TOKEN_EXPIRY = 3600

def generate_hashed_password(password: str) -> str:
    # 1. Bcrypt requires bytes, so encode the password
    # 2. Truncate to 72 bytes to satisfy the algorithm's limit 
    password_bytes = password.encode('utf-8')[:72]
    
    # 3. Generate a salt and hash the password
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(password_bytes, salt)
    return hashed_password.decode('utf-8')

def verify_password(password: str, hashed_password: str) -> bool:
    # 1. Encode the input password and truncate
    password_bytes = password.encode('utf-8')[:72]
    
    # 2. Encode the stored hash string back to bytes for comparison
    hashed_bytes = hashed_password.encode('utf-8')
    return bcrypt.checkpw(password_bytes, hashed_bytes)


def create_access_token(user_data: dict, expiry:timedelta= None, refresh: bool = False):
    payload = {}
    payload["user"] = user_data
    # payload["exp"] = datetime.now() + (expiry if expiry is not None else timedelta(seconds=ACCESS_TOKEN_EXPIRY))
    payload["exp"] = datetime.now(timezone.utc) + (
        expiry if expiry is not None else timedelta(seconds=ACCESS_TOKEN_EXPIRY)
    )
    
    payload["jti"] = str(uuid.uuid4())
    payload["refresh"] = refresh


    token = jwt.encode(payload=payload, key=Config.JWT_SECRET_KEY, algorithm=Config.JWT_ALGORITHM)
    return token


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, key=Config.JWT_SECRET_KEY, algorithms=[Config.JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        logging.error("Token has expired")
        raise TokenExpiredException()
    except jwt.InvalidTokenError:
        logging.error("Invalid token")
        raise InvalidTokenException()



# URL-safe token serializer
token_serializer = URLSafeTimedSerializer(secret_key=Config.JWT_SECRET_KEY, salt="email-configuration" )

# Serialize data to a URL-safe token
def create_url_safe_token(data: dict) -> str:
    token = token_serializer.dumps(data)
    return token

#getting and decoding url safe token 
def decode_url_safe_token(token: str) -> dict:
    try:
        data = token_serializer.loads(token)
        return data
    except Exception as e:
        logging.error(f"Error decoding URL-safe token: {e}")
        raise InvalidTokenException()


# from passlib.context import CryptContext

# pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# def generate_hashed_password(password: str) -> str:
    # Force truncation to 72 bytes to satisfy bcrypt's internal limit
    # This prevents the ValueError regardless of input length 
    # safe_password = password.encode('utf-8')[:72]
    # hashed_password = pwd_context.hash(safe_password)
    # return hashed_password


# def verify_password(password: str, hashed_password: str) -> bool:
    # Force truncation to 72 bytes to satisfy bcrypt's internal limit
    # This prevents the ValueError regardless of input length 
    # safe_password = password.encode('utf-8')[:72]
    # return pwd_context.verify(safe_password, hashed_password)
