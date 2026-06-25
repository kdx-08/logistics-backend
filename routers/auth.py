from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from config import OWNER_USERNAME, OWNER_PASSWORD

router = APIRouter(prefix="/api/auth", tags=["auth"])

class LoginRequest(BaseModel):
    username: str
    password: str

@router.post("/login")
def login(credentials: LoginRequest):
    if credentials.username == OWNER_USERNAME and credentials.password == OWNER_PASSWORD:
        return {"success": True, "message": "Login successful"}

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid username or password"
    )
