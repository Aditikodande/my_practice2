from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime, date

class CreateUser(BaseModel):
    userId: int
    firstName: str
    lastName: str
    email: EmailStr
    phone: str
    age: int
    gender: str
    birthDate: date
    joiningDate: datetime
    isActive: bool = True

class UpdateUser(BaseModel):
    firstName: Optional[str] = None
    # lastName: Optional[str] = None
    # email: Optional[EmailStr] = None
    # phone: Optional[str] = None
    # age: Optional[int] = None
    # gender: Optional[str] = None
    # birthDate: Optional[date] = None
    # joiningDate: Optional[datetime] = None
    # isActive: Optional[bool] = None



class RedisUser(BaseModel):
    name:str
    age:int


class UpdateRedisUser(BaseModel):
    name: Optional[str] = None
    # age: Optional[int] = None


#class AuthUser(Basemodel):
