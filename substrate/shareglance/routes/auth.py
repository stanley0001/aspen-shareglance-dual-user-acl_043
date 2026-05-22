from fastapi import APIRouter, HTTPException

from shareglance.auth import issue_token
from shareglance.models import user_store
from shareglance.schemas import LoginRequest, LoginResponse


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest) -> LoginResponse:
    user = user_store.by_username(payload.username)
    if user is None or user.password != payload.password:
        raise HTTPException(status_code=401, detail="invalid credentials")
    return LoginResponse(token=issue_token(user.user_id), user_id=user.user_id)
