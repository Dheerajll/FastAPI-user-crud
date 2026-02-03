from fastapi import HTTPException
from app.db import session 
import asyncpg as pg
from app.api.v1.schemas.users import CreateUser,Message,User
from app.core.security import hashPassword
from app.redis_client import redis_cache
async def create_user(new_user:CreateUser):
    query = """
    INSERT INTO users (name,email,password_hash,role)
    VALUES ($1,$2,$3,$4)
"""
    try:
        async with session.pool.acquire() as conn:
            user = await conn.fectchrow(query,new_user.name,new_user.email,hashPassword(new_user.passowrd),new_user.role)
        return CreateUser(**(dict(user)))
    except pg.PostgresError as e:
        raise HTTPException(status_code=500,detail=str(e))
    
async def get_user(email:str) -> User:

    query="""
    SELECT * FROM users WHERE email = $1;
"""
    try:
        async with session.pool.acquire() as conn:
            user = await conn.fetchrow(query,email)
        if not user:
            raise HTTPException(status_code=404,detail="User not found...")
        return User(**(dict(user)))
    except pg.PostgresError as e:
        raise HTTPException(status_code=500,detail=str(e))
    

async def delete_user(email:str):
    query="""
    SELECT * FROM users WHERE email = $1;
"""
    del_query="""
    DELETE FROM users WHERE email = $1
"""
    try:
        async with session.pool.acquire() as conn:
            user = await conn.fetchrow(query,email)
            if not user:
                raise HTTPException(status_code=500,detail="User not found.")
            await conn.execute(del_query,email)
        return Message(status="User deleted.")
    except pg.PostgresError as e:
        raise HTTPException(status_code=500,detail=str(e))

async def update_active_status(email:str,is_active:bool):
    query="""
    UPDATE users SET is_active = $1
    WHERE email = $2;
"""
    try:
        async with session.pool.acquire() as conn:
            await conn.execute(query,is_active,email)
        return
    except pg.PostgresError as e:
        raise HTTPException(status_code=500,detail=str(e))
    
