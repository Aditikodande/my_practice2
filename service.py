import datetime

from fastapi import HTTPException
from mongoengine.errors import DoesNotExist

from app.models import UserData
from bson import ObjectId
from app.models import UserMarks
from mongoengine.queryset.visitor import Q
import os
import time
import random
import smtplib
import xlsxwriter
from faker import Faker
from pymongo import MongoClient
import threading
from app.db import redis_client

counter=0
lock=threading.Lock()



def get_user_by_id(user_id):
    return UserData.objects.get(userId=user_id)


def get_all_users():
    return UserData.objects()


def create_user(data):
    user = UserData(**data)
    user.save()
    return user


def update_user(user_id, user_data):
    existing_user = UserData.objects.get(userId=user_id)

    update_data = {}

    # Only update provided fields
    for field, value in user_data.items():
        if value is not None:
            update_data[field] = value

    if update_data:
        existing_user.update(**update_data)

    return UserData.objects.get(userId=user_id)


def delete_user(user_id):
    user = UserData.objects.get(userId=user_id)
    user.delete()

def insert_users_in_excel(start_timestamp, end_timestamp):
    data = Q()
    file = str(datetime.datetime.now().strftime("%d-%m-%Y"))

    target_directory = f"C:\\Users\\uk\\OneDrive\\Desktop\\my_practice2\\app{file}"

    os.umask(0)
    os.makedirs(target_directory, exist_ok=True, mode=0o777)

    try:
        if start_timestamp:
            start_dt = datetime.datetime.strptime(start_timestamp, "%Y-%m-%dT%H:%M")
            data &= Q(createdAt__gte=start_dt)

        if end_timestamp:
            end_dt = datetime.datetime.strptime(end_timestamp, "%Y-%m-%dT%H:%M")
            data &= Q(createdAt__lte=end_dt)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid date format")

    try:
        usecase_data = UserData.objects(data).order_by("createdAt")
    except Exception:
        raise HTTPException(status_code=500, detail="Error processing report")

    logo_path = os.path.join(os.getcwd(), 'Python-logo-notext.svg.png')

    if usecase_data:

        filename = os.path.join(
            target_directory,
            "my_Report_{}.xlsx".format(
                datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            ),
        )

        workbook = xlsxwriter.Workbook(filename)
        workbook.use_zip64()

        cell_format2 = workbook.add_format({
            'font_size': 10, 'align': 'center',
            'valign': 'vcenter', 'text_wrap': True, 'border': 1
        })

        header_format = workbook.add_format({
            'bold': True, 'font_size': 40,
            'align': 'center', 'valign': 'vcenter', 'border': 1
        })

        date_format = workbook.add_format({
            'align': 'center', 'valign': 'vcenter',
            'font_size': 12, 'bold': True, 'border': 1
        })

        report_name_format = workbook.add_format({
            'align': 'center', 'valign': 'vcenter',
            'font_size': 15, 'bold': True, 'border': 1
        })

        cell_format = workbook.add_format({
            'bg_color': '#fabf8f', 'bold': True,
            'font_size': 10, 'align': 'center',
            'valign': 'vcenter', 'text_wrap': True, 'border': 1
        })

        worksheet = workbook.add_worksheet()
        worksheet.set_column("A:AZ", 20)
        worksheet.set_default_row(50)

        worksheet.insert_image('A1', logo_path, {'x_scale': 0.1, 'y_scale': 0.07})

        worksheet.merge_range("A1:G1", "users", header_format)
        worksheet.merge_range(
            "A2:B2",
            f"Date: {datetime.datetime.now().strftime('%d-%m-%Y')}",
            date_format
        )
        worksheet.merge_range(
            "C2:F2",
            "Users data",
            report_name_format
        )

        headers = [
            "userId", "firstName", "lastName", "email", "phone",
            "age", "gender", "birthDate", "joiningDate", "isActive", "createdAt"
        ]

        for index, header in enumerate(headers):
            worksheet.write(2, index, header, cell_format)

        for row, query in enumerate(usecase_data, start=3):
            result = query.payload()

            count = row - 2
            #worksheet.write(row, 0, count, cell_format2)

            worksheet.write(row, 0, result.get("userId"), cell_format2)
            worksheet.write(row, 1, result.get("firstName"), cell_format2)
            worksheet.write(row, 2, result.get("lastName"), cell_format2)
            worksheet.write(row, 3, result.get("email"), cell_format2)
            worksheet.write(row, 4, result.get("phone"), cell_format2)
            worksheet.write(row, 5, result.get("age"), cell_format2)
            worksheet.write(row, 6, result.get("gender"), cell_format2)
            worksheet.write(row, 7, result.get("birthDate"), cell_format2)
            worksheet.write(row, 8, result.get("joiningDate"), cell_format2)
            worksheet.write(row, 9, result.get("isActive"), cell_format2)
            worksheet.write(row, 10, result.get("createdAt"), cell_format2)

        workbook.close()

        return {
            "Type": "my_report",
            "Datatype": "Report",
            "File_Path": filename   
        }

def user_marksdata(currentPage,perPage,search_text,start_timestamp,end_timestamp):
    data={}
    result= {
    "labels": [],
    "datasets": [],
    "count" : 0,
    "page_no":currentPage or 1,
    "page_size": perPage or 15,
            }
    page_no = currentPage or 1
    page_len = result["page_size"]

    data=Q()
    if search_text:   
        data &= (
            Q(userId__icontains=search_text) |
            Q(firstName__icontains=search_text) |
            Q(lastName__icontains=search_text)
        )
    
    try:
        if start_timestamp:
                    start_date = datetime.datetime.strptime(start_timestamp, "%Y-%m-%dT%H:%M")
                
                    data &= Q(createdAt__gte = start_date)
                    print(start_date)
        if end_timestamp:
                    end_date = datetime.datetime.strptime(end_timestamp, "%Y-%m-%dT%H:%M")
                
                    data &= Q(createdAt__lte = end_date)
    except Exception:
                raise HTTPException(status_code=400, detail="Invalid date format")
    
    offset = (page_no - 1) * page_len
    total_count = UserData.objects(data).count()

    try:
        logs = (
            UserData.objects(data)
            .order_by("createdAt")
            .skip(offset)
            .limit(page_len)
        )
    except Exception:
                raise HTTPException(status_code=500, detail="Error processing users")
    ListData = []   
    if any(logs):
           for log in logs:
                dictData = {}
                payload = log.payload() 
                dictData["userId"] = payload.get("userId")
                dictData["firstName"] = payload.get("firstName")
                dictData["lastName"] = payload.get("lastName")
                dictData["email"] = payload.get("email")
                dictData["phone"] = payload.get("phone")
                dictData["age"] = payload.get("age")
                dictData["gender"] = payload.get("gender")
                dictData["birthDate"]=payload.get("birthDate")
                dictData["joiningDate"]=payload.get("joiningDate")
                dictData["isActive"]=payload.get("isActive")
                dictData["createdAt"]=payload.get("createdAt")
                try:
                    marksdata=UserMarks.objects.get(userId=payload.get("userId"))
                    dictData["physics"]=marksdata.physics
                    dictData["chemistry"] = marksdata.chemistry
                    dictData["biology"] = marksdata.biology
                    dictData["history"] = marksdata.history
                    dictData["geography"] = marksdata.geography
                except DoesNotExist as e:
                        dictData["physics"] = 0
                        dictData["chemistry"] = 0
                        dictData["biology"] = 0
                        dictData["history"] = 0
                        dictData["geography"] = 0
                ListData.append(dictData)
    result["labels"] = [
           "userId",
           "firstName",
           "lastName",
           "email",
           "phone",
           "age",
           "gender",
           "birthDate",
           "joiningDate",
           "isActive",
           "createdAt",
           "physics",
           "chemistry",
           "biology",
           "history",
           "geography"
    ]

    start_index = (page_no - 1) * page_len
    end_index = start_index + page_len
    paginated_data = ListData[start_index:end_index]
    result["count"] = total_count
    result["datasets"] = paginated_data
    return result





def send_data():
         fake = Faker()
         client = MongoClient("mongodb://localhost:27017/")
         db = client["car_db"]
         collection = db["my_cars"]
         cars = []
         for _ in range(100000):
            car = {
                 "name": fake.company() + " " + random.choice(["X", "GT", "Turbo", "Sport"]),
                 "origin": fake.city() + ", " + fake.country(),
                 "speed": f"{random.randint(180, 300)} mph"
                 }
            cars.append(car)
            result = collection.insert_many(cars)
            print("cars inserted")
            #print("running safely")



def create_excel():
    client = MongoClient("mongodb://localhost:27017/")
    db = client["car_db"]
    collection = db["my_cars"]
    fetched_data = list(
        collection.find().sort("_id", -1).limit(100000)
    )

    workbook = xlsxwriter.Workbook("cars1.xlsx")
    worksheet = workbook.add_worksheet()

    header_format = workbook.add_format({
        "bold": True,
        "text_wrap": True,
        "valign": "vcenter",
        "align": "center",
        "border": 2,
        "bg_color": "#D7E4BC"
    })

    cell_format = workbook.add_format({
        "border": 2,
        "align": "center",
        "valign": "vcenter"
    })

    date_format = workbook.add_format({
        "border": 2,
        "align": "center",
        "valign": "vcenter",
        "bold": True,
        "font_size": 15
    })

    merge_format = workbook.add_format({
        "bold": True,
        "border": 2,
        "border_color": "black",
        "align": "center",
        "valign": "vcenter",
        "fg_color": "#b2ffff",
        "font_size": 30
    })

    headers = ["Car Name", "Origin", "Top Speed"]

    today = datetime.datetime.now().strftime("%d-%m-%Y %H:%M:%S")

    worksheet.merge_range("A1:C1", "Cars Report", merge_format)

    worksheet.insert_image(
        "A1",
        "Python-logo-notext.svg.png",
        {"x_scale": 0.04, "y_scale": 0.06}
    )

    worksheet.write(1, 0, today, date_format)

    for col, header in enumerate(headers):
        worksheet.write(2, col, header, header_format)

    for row, car in enumerate(fetched_data, start=3):

        worksheet.write(row, 0, car["name"], cell_format)
        worksheet.write(row, 1, car["origin"], cell_format)
        worksheet.write(row, 2, car["speed"], cell_format)

    worksheet.set_column("A:C", 30)
    worksheet.set_default_row(30)

    workbook.close()




def get_sum1():
    global counter
    with lock:
         counter+=1
         print(counter)
    

def get_sum2():
    #lock=threading.Lock()
    global counter
    with lock:
         counter+=1
         print(counter)


# def get_user_by_redis(user_id):
#     cached_item = redis_client.get(user_id)
#     if cached_item:
#         return {"user_id": user_id, "cached": True, "data": cached_item.decode('utf-8')}
#     user_data = f"Item data for {user_id}"
#     redis_client.set(f"user_{user_id}", user_data)
#     return {"user_id": user_id, "cached": False, "data": user_data}



# def add_redis_user(redis_client,key,data):
#     try:
#         redis_client.hset(name=key, mapping=data)
#         print("got user")
#         return True
#     except Exception as e:
#         print(f"Error occurred while inserting data: {e}")
#         return False
     
def add_redis_user(redis_client, key, data):
    try:
        redis_client.hset(name=key, mapping=data)
        print(redis_client)
        return True
    except Exception as e:
        print(f"Error occurred while inserting data: {e}")
        return False


def get_redis_user(redis_client, key):
    try:
        redis_user = redis_client.hgetall(key)

        if not redis_user:
            return None
        
        return redis_user
    except Exception as e:
        print(f"Error occurred while fetching data: {e}")
        return None
    

# def get_redis_user_with_time(redis_client, key):
#     try:
#         redis_user = redis_client.hgetall(key)

#         if not redis_user:
#             return None
        
#         return redis_client.setex(key,3600,redis_user)

#     except Exception as e:
#         print(f"Error occurred while fetching data: {e}")
#         return None
    
def delete_redis_user(redis_client, key):
    try:
        redis_user=redis_client.delete(key)
        if redis_user:
             return True
        else:
             return False
    
    except Exception as e:
        print(f"Error occurred while deleting data: {e}")
        return None



def update_redis_user(redis_client, key, data):
    try:
        if not redis_client.exists(key):
            return None

        redis_client.hset(key, mapping=data)

        redis_client.expire(key, 3600)

        updated_data = redis_client.hgetall(key)

        return updated_data

    except Exception as e:
        print(f"Error updating data: {e}")
        return None
