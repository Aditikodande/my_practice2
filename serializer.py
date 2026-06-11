def user_serializer(user):
    return {
        "userId": user.userId,
        "firstName": user.firstName,
        "lastName": user.lastName,
        "email": user.email,
        "phone": user.phone,
        "age": user.age,
        "gender": user.gender,
        "birthDate": user.birthDate,
        "joiningDate": user.joiningDate,
        "isActive": user.isActive,
        "createdAt": user.createdAt
    }