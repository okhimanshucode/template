from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class LoginRequest(BaseModel):
    """Login request schema"""
    email: EmailStr
    password: str

class LoginResponse(BaseModel):
    """Login response schema"""
    access_token: str
    token_type: str
    expires_in: int
    employee: dict

class LogoutResponse(BaseModel):
    """Logout response schema"""
    message: str
    employee_id: str

class EmployeeInfo(BaseModel):
    """Employee information schema"""
    id: str
    name: str
    email: str
    role: str
    department: str
    created_at: datetime
    updated_at: datetime

class TokenRefreshResponse(BaseModel):
    """Token refresh response schema"""
    access_token: str
    token_type: str
    expires_in: int

class AuthError(BaseModel):
    """Authentication error schema"""
    detail: str
    message: str
    type: str = "auth_error"
