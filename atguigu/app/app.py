from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from atguigu.app.routers import chat, realtime, admin
from atguigu.app.swagger_security import SwaggerAuth
from atguigu.common.settings import get_settings

app = FastAPI()
SwaggerAuth(app)

app.include_router(chat.router)
app.include_router(realtime.router)
app.include_router(admin.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],

)
