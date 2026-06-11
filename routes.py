from fastapi import APIRouter, HTTPException, status,Query
from app.schema import CreateUser, UpdateUser,RedisUser,UpdateRedisUser
from app.service import *
from app.serializer import user_serializer
from app.models import UserData
from typing import Optional
import threading
import redis
from app.db import redis_client
import pickle


router = APIRouter()

# api to get user by id
@router.get("/{user_id}")
def get_user(user_id: int):
    try:
        user = get_user_by_id(user_id)
        
        # convert mongo object → dict using payload()
        return user.payload()

    except UserData.DoesNotExist:
        users = get_all_users()
        
        # return list of dicts
        return [u.payload() for u in users]

#api to create user
@router.post("/", status_code=status.HTTP_201_CREATED)
def create(user: CreateUser):

    # convert pydantic → dict
    payload = user.dict()

    new_user = create_user(payload)

    return {
        "message": "User created successfully",
        # optional: return created data
        #"data": new_user.payload()
    }

# api to update user
@router.put("/{user_id}")
def update(user_id: int, user: UpdateUser):
    try:
        updated = update_user(user_id, user.dict(exclude_unset=True))
        return {
            "message": "User updated successfully",
            "data": updated.payload()
        }

    except UserData.DoesNotExist:
        payload = user.dict(exclude_unset=True)  
        payload["userId"] = user_id              
        new_user = create_user(payload)

        return {
            "message": "User not found. Created new user",
            "data": new_user.payload()
        }
    
@router.delete("/{user_id}")
def delete(user_id: int):
    try:
        delete_user(user_id)
        return {"message": "User deleted successfully"}

    except UserData.DoesNotExist:
        raise HTTPException(status_code=404, detail="User not found")


#generating excel
@router.get("/users/get-excel")
def generate_excel(
    start_timestamp: Optional[str] = Query(None, description="yyyy-mm-ddTHH:MM"),
    end_timestamp: Optional[str] = Query(None, description="yyyy-mm-ddTHH:MM"),
):

    try:
        result = insert_users_in_excel(start_timestamp, end_timestamp)
        return result  

    except UserData.DoesNotExist:
        raise HTTPException(status_code=404, detail="report not found")



#pagination api
@router.get("/users/user-marks")
def fetchuser_marks(
    currentPage: Optional[int] = None,
    perPage: Optional[int] = None,
    search_text: Optional[str] = Query(None, description="userId/firstName/lastName"),
    start_timestamp: Optional[str] = Query(None, description="YYYY-MM-DDddTHH:MM"),
    end_timestamp: Optional[str] = Query(None, description="YYYY-MM-DDddTHH:MM"),
):

    return user_marksdata(
        currentPage, perPage, search_text, start_timestamp, end_timestamp
    )



#sending data to db using threads
@router.post("/insert_cars", status_code=status.HTTP_201_CREATED)
async def create():
    thread1= threading.Thread(target=send_data)
    thread1.start()
    thread2 = threading.Thread(target=create_excel)
    thread2.start()

    return {"message": "Success"}

#using mutex concept to lock 
@router.get("/users/using_threads",status_code=status.HTTP_200_OK)
def create_mutex():
    thread1=threading.Thread(target=get_sum1)
    thread1.start()
    thread2=threading.Thread(target=get_sum2)
    thread2.start()

    return {
        "message":"success"
    }


#api to insert data in redis
@router.post("/insert_data_in_redis/{key}")
def insert_data(key: str, user: RedisUser):
    redis_user = add_redis_user(redis_client, key, user.dict())
    
    if redis_user:
        return {"message": "Data stored successfully"}

    return {"message": "Failed to store data"}

#api to get data from redis
@router.get("/get_data_from_redis/{key}")
def get_data(key: str):
    redis_user = get_redis_user(redis_client, key)

    if not redis_user:
        return {"message": "No data found"}

    return redis_user


# Store the item in Redis with an expiration time of 1 hour (3600 seconds)
# @router.get("/get_data_from_redis_with_time/{key}")
# def get_data(key: str):
#     redis_user = get_redis_user_with_time(redis_client, key)

#     if not redis_user:
#         return {"message": "No data found"}

#     return redis_user

#updating api using redis
@router.put("/update_data_in_redis/{key}")
def update_data(key: str, user: UpdateRedisUser):
    updated_user = update_redis_user(redis_client,key,user.dict(exclude_unset=True))

    if not updated_user:
        return {"message": "Key not found"}

    return {
        "message": "Data updated successfully",
        "data": updated_user
    }

#api to delete data from redis
@router.delete("/delete_data_from_redis/{key}")
def delete_data(key: str):
    redis_user = delete_redis_user(redis_client, key)

    if not redis_user:
        return {"message": "No data found"}

    return {"message": "data deleted successfully"}




