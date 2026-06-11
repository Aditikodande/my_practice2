import datetime
from mongoengine import (
    Document, IntField, StringField,
    BooleanField, DateTimeField, DateField, EmailField
)


class UserData(Document):
    userId = IntField(null=True)

    firstName = StringField(null=True)
    lastName = StringField(null=True)

    email = EmailField(null=True)
    phone = StringField(null=True)

    age = IntField(null=True)
    gender = StringField(null=True)

    birthDate = DateField(null=True)
    joiningDate = DateTimeField(null=True)

    isActive = BooleanField(default=True)

    createdAt = DateTimeField(default=datetime.datetime.utcnow)

    meta ={"db": "user", "collection": "UserData"}

    def payload(self):
            return {
                "userId": self.userId,
                "firstName": self.firstName,
                "lastName": self.lastName,
                "email": self.email,
                "phone": self.phone,
                "age": self.age,
                "gender": self.gender,
                "birthDate": self.birthDate,
                "joiningDate": self.joiningDate,
                "isActive": self.isActive,
                "createdAt": self.createdAt
            }

class UserMarks(Document):
    userId = IntField(null=True)
    physics = IntField(null=True)
    chemistry = IntField(null=True)
    biology = IntField(null=True)
    history = IntField(null=True)
    geography = IntField(null=True)
    meta ={"db": "user", "collection": "UserMarks"}



class AuthUser(Document):
    email = EmailField(null=True)
    password=StringField(null=True)
    meta ={"db": "user", "collection": "AuthUser"}