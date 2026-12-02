from typing import Annotated

from fastapi import Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession

from atguigu.app.schemas import CurrentUser
from atguigu.app.services.admin import HandoffService
from atguigu.app.services.auth import require_authorized_user
from atguigu.app.services.chat import ChatService
from atguigu.infrastructure.db import get_async_session
# session注入
SessionDep = Annotated[AsyncSession, Depends(get_async_session)]

#chat服务注入

def get_chat_service(session: SessionDep):
    return ChatService(session)
# chatService:ChatServiceDep
ChatServiceDep = Annotated[ChatService, Depends(get_chat_service)]

# 工单服务注入
def get_handoff_service(session: SessionDep):
    return HandoffService(session)


HandoffServiceDep = Annotated[HandoffService, Depends(get_handoff_service)]


def require_user_info(authorization: Annotated[str | None, Header()] = None) -> CurrentUser:
    return require_authorized_user(authorization, "user")
# user_info:UserDep
UserDep = Annotated[CurrentUser, Depends(require_user_info)]


def require_staff_info(authorization: Annotated[str | None, Header()] = None) -> CurrentUser:
    return require_authorized_user(authorization, "staff")


StaffDep = Annotated[CurrentUser, Depends(require_staff_info)]


def require_admin_info(authorization: Annotated[str | None, Header()] = None) -> CurrentUser:
    return require_authorized_user(authorization, "admin")


AdminDep = Annotated[CurrentUser, Depends(require_admin_info)]
