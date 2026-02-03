from redis import Redis
#creating a redis cache
redis_cache = Redis(host="localhost",port=6379,db=0,decode_responses=True)