import os
from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from pwdlib import PasswordHash
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from dotenv import load_dotenv
from database import get_user

load_dotenv()
SECRET_KEY = os.getenv('SECRET_KEY')
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv(
    'ACCESS_TOKEN_EXPIRE_MINUTES',60))
password_hash = PasswordHash.recommended()
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/login"
)

def hash_password(password):
    return password_hash.hash(
        password
    )

def verify_password(plain_password,hash_password):
    return password_hash.verify(
        plain_password,
        hash_password
    )

def create_access_token(username):
    expire = (datetime.now(timezone.utc) + \
            timedelta(ACCESS_TOKEN_EXPIRE_MINUTES))
    payload = {
       "sub":username,
       "exp":expire
    }
    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )
    return token

def authenticate_user(username,password):
    user = get_user(username)
    if not user:
        return None
    if not verify_password(password,user['password']):
        return None
    return user

def get_current_user(token:str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED, 
        detail="Invalid or expired token", 
        headers={"WWW-Authenticate": "Bearer" })
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=ALGORITHM
        )
        username = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = get_user(username)
    if user is None:
        raise credentials_exception
    return user

    



