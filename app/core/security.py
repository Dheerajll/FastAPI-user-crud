from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
import jwt
from jwt.exceptions import PyJWTError
from pwdlib import PasswordHash
from datetime import timedelta,datetime,timezone
from app.core.config import settings

hasher = PasswordHash.recommended()

def hashPassword(password:str):
    return hasher.hash(password)

def verify_password(plain_password,hashed_passowrd):
    return hasher.verify(plain_password,hashed_passowrd)



def create_access_token(data:dict,expiry_time: timedelta | None = None):
    to_encode = data.copy()
    expiry = datetime.now(timezone.utc) + (expiry_time if expiry_time else timedelta(minutes=settings.token_expiry_time))

    to_encode.update({'exp':expiry})
    encoded_jwt = jwt.encode(to_encode,settings.token_secret_key,algorithm=settings.ALGORITHM)

    return encoded_jwt


def create_refresh_token(data:dict,expiry_time: timedelta | None = None):
    to_encode = data.copy()
    expiry = datetime.now(timezone.utc) + (expiry_time if expiry_time else timedelta(minutes=settings.refresh_token_expiry))

    to_encode.update({'exp':expiry})
    encoded_jwt = jwt.encode(to_encode,settings.token_secret_key,algorithm=settings.ALGORITHM)

    return encoded_jwt


def decode_token(token:str):
    return jwt.decode(token,settings.token_secret_key,algorithms=[settings.ALGORITHM])

    

