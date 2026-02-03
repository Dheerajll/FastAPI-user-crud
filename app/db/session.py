import asyncpg

DATABASE_CONFIG = {
    'user':'postgres',
    'password':'adminpassword',
    'host':'localhost',
    'port':5432,
    'database':'ParcelTracerTest'
}

pool : asyncpg.pool.Pool

async def connect():
    global pool
    pool = await asyncpg.create_pool(**DATABASE_CONFIG)

async def close():
    global pool 
    await pool.close()