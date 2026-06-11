from fastapi import FastAPI
from app.db import connect_db
from app.routes import router as user_router
#from app.routes import router as user_router
app = FastAPI()

@app.on_event("startup")
def startup_db():
    connect_db()



app.include_router(user_router)
#app.include_router()