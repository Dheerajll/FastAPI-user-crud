from fastapi import FastAPI,HTTPException,Response
from contextlib import asynccontextmanager
from app.db import session as session
import asyncpg as pg
from app.api.v1 import auth
from app.redis_client import redis_cache
@asynccontextmanager
async def lifespan(app:FastAPI):
    try:
        await session.connect()
        print('Database connected...')
    except pg.PostgresError as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    yield

    await session.close()
    print("Database closed.")

app = FastAPI(title='Test Backend',lifespan=lifespan)
app.include_router(auth.router,prefix="/api/v1")
@app.get('/')
def home():
    return "Welcome to home."

@app.get('/set-cookie')
def set_cookie(response:Response):
    response.headers['X-customHeader']="This is me"
    response.set_cookie(key='cookie',value='canberead')
    response.set_cookie(key='cookie2',value="can'tberead",httponly=True)
    return "Hellow cookie set"
