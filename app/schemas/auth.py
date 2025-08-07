from typing import Optional
from pydantic import BaseModel, EmailStr


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RegisterRequest(BaseModel):
    email: EmailStr
    nombre_usuario: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    email: str


class TokenPayload(BaseModel):
    sub: Optional[str] = None  # subject (user_id)
    email: Optional[str] = None
    exp: Optional[int] = None  # expiration time
