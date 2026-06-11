from mongoengine import connect
import redis

# def connect_db():
#     connect(
#         db="user",
#         host="mongodb://localhost:27017/user"
#     )


def connect_db():
    try:
        connect(
            db="user",
            host="mongodb://localhost:27017/user"
        )
        print("MongoDB connected successfully")
    except Exception as e:
        print("MongoDB connection error:", e)


def get_redis_client():
    try:
        client = redis.Redis(
            host="localhost",
            port=6379,
            db=0,
            decode_responses=True
        )
        client.ping()  # check connection
        print("Redis connected successfully")
        return client
    except Exception as e:
        print("Redis connection error:", e)
        return None


redis_client = get_redis_client()



# redis_client = redis.Redis(
#     host="localhost",
#     port=6379,
#     db=0,
#     decode_responses=True
# )
# redisObj = redis.Redis(host="0.0.0.0", port=6379, db=0)
# redisObj = redis.StrictRedis(charset="utf-8", decode_responses=True)
