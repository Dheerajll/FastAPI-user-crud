from fastapi import Depends,HTTPException,Response
from fastapi.security import OAuth2PasswordRequestForm
from app.db.repository.users import get_user,create_user,update_active_status
from app.core.security import verify_password,create_access_token,create_refresh_token,decode_token
from app.api.v1.schemas.users import CreateUser,Token,Message,ShowUser
from datetime import timedelta
import jwt
from jwt.exceptions import PyJWTError
from app.redis_client import redis_cache
import asyncpg as pg

async def register_user(new_user:CreateUser):
    try:
        user = await create_user(new_user) 
        return user
    except pg.UniqueViolationError as e:
        raise ValueError("Email already registered")
    
async def authenticate_user(username:str,password:str):
    
    user = await get_user(username)
    if verify_password(password,user.password_hash):
        return user
    raise ValueError("Wrong Password")

async def login_user(response:Response,form:OAuth2PasswordRequestForm = Depends()):
    username = form.username
    password = form.password

    try:
        user = await authenticate_user(username,password)
        await update_active_status(user.email,True)
        data = {
            'id':user.id,
            'email':user.email,
            'role':user.role,
        }
        token = create_access_token(data,timedelta(minutes=60))
        refresh_token = create_refresh_token(data,timedelta(days=7))

        #store the refresh token in redis cache
        redis_cache.set(f"refresh_{user.id}",refresh_token,ex=7*24*60*60)

        #setting the cookie for refresh token in browser
        response.set_cookie(
            key="refresh_token",
            value=refresh_token,
            httponly=True,
            samesite="lax",
            path="/api/v1/auth/refresh" #only sends cookie as request to the given path
        )
        
        return Token(access_token=token)
    except PyJWTError or ValueError as e:
        raise HTTPException(status_code=500,detail=str(e))

def validate_refresh_token(token:str):
    payload = decode_token(token)
    user_id = payload.get('id')

    stored_token = redis_cache.get(f"refresh_{user_id}")
    if stored_token == token:
        return payload
    raise ValueError("Token expired..")
    

def refresh_access_token(response:Response,token:str):
    try:
        payload = validate_refresh_token(token)
        
        access_token = create_access_token(payload)
        new_refresh_token = create_refresh_token(payload)

        #stored new refresh token in redis cache
        redis_cache.set(f"refresh_{payload.get('id')}",new_refresh_token,ex=7*24*60*60)

        #set cookie
        response.set_cookie(
            key="refresh_token",
            value=new_refresh_token,
            httponly=True,
            samesite="lax",
            path="/api/v1/auth/refresh"
        )
        return Token(access_token=access_token)
    
    except ValueError as e:
        raise HTTPException(status_code=400,detail=str(e))

def logout_user(response:Response,current_user:ShowUser):
    user_id = current_user.id
    #deleting the  refresh token in redis cache
    redis_cache.delete(f"refresh_{user_id}")

    #deleting the refresh token cookie
    response.delete_cookie(
        key="refresh_token",
        path="/api/v1/auth/refresh",
        samesite='lax'
    )
    return Message(status="Logged out..")

    