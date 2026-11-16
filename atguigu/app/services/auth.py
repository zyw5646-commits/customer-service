import jwt
from fastapi import HTTPException
from pydantic import ValidationError

from atguigu.app.schemas import CurrentUser
from atguigu.common.settings import get_settings


def require_authorized_user(authorization: str | None, *roles: str) -> CurrentUser:
    scheme, _, token = (authorization or "").partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        raise HTTPException(status_code=401, detail="Unauthorized")

    try:
        current_user = decode_token(token.strip())
    except (jwt.InvalidTokenError, ValidationError) as exc:
        raise HTTPException(status_code=401, detail="Unauthorized") from exc

    if current_user.role not in roles:
        raise HTTPException(status_code=403, detail="Forbidden")
    return current_user


def decode_token(access_token: str) -> CurrentUser:
    payload = jwt.decode(access_token, key=get_settings().jwt_secret, algorithms=["HS256"])
    return CurrentUser.model_validate(payload)


def encode_token(user: CurrentUser) -> str:
    return jwt.encode(user.model_dump(mode="json"), key=get_settings().jwt_secret, algorithm="HS256")
