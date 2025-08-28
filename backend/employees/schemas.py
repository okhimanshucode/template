from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional
from datetime import datetime, date, time
from enum import Enum
import uuid

class UserRole(str, Enum):
    MANAGER = "manager"
    EMPLOYEE = "employee"
    ADMIN = "admin"

class EmployeeAvailability(BaseModel):
    day_of_week: int
    is_available: bool
    start_time: time
    end_time: time
    employee_id: Optional[str] = None

class EmployeePreferences(BaseModel):
    preferred_shifts: List[str]
    preferred_days: List[str]
    max_hours_per_week: int
    employee_id: Optional[str] = None
    

# class Employee(BaseModel):
#     id: str
#     name: str
#     email: EmailStr
#     role: str
#     contract_hours: int
#     max_hours: int
#     hourly_rate: float
#     skills: List[str]
#     availability: List[EmployeeAvailability] = []
#     preferences: Optional[EmployeePreferences] = None

class Campaign(BaseModel):
    campaign_id: uuid.UUID
    campaign_name: str
    client_name: str
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    status: str
    description: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    created_by: Optional[str] = None
    updated_by: Optional[str] = None

class CampaignResponse(BaseModel):
    status: str
    code: int
    data: List[Campaign]

class CampaignCreate(BaseModel):
    campaign_name: str
    client_name: str
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    status: str
    description: Optional[str] = None
    created_by: Optional[str] = None

class CampaignUpdate(BaseModel):
    campaign_name: Optional[str] = None
    client_name: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    status: Optional[str] = None
    description: Optional[str] = None
    updated_by: Optional[str] = None            

class CampaignDelete(BaseModel):
    campaign_id: uuid.UUID
    deleted_by: Optional[str] = None

class EmployeeInternalResponse(BaseModel):
    id: uuid.UUID
    name: str
    email: EmailStr = Field(alias='email_address')
    location: Optional[str] = None
    building_name: Optional[str] = None
    designation: Optional[str] = None
    campaign: Optional[int] = None
    floor: Optional[str] = None
    lob: Optional[str] = None
    workdays: Optional[str] = None
    managers: Optional[str] = None
    it_tags: Optional[str] = None
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    external_employee_id: Optional[str] = None
    campaigns: Optional[List[Campaign]] = None
    
    # Role fields from the JOIN query
    role_names: Optional[str] = None
    role_ids: Optional[List[str]] = None

    class Config:
        from_attributes = True
        populate_by_name = True



class EmployeeResponse(BaseModel):
    """
    Standard success response model for creating an employee.
    Wraps the employee data in a standard message/code envelope.
    """
    status: str
    code: int
    data: List[EmployeeInternalResponse]

class EmployeeAvailabilityResponse(BaseModel):
    status: str
    code: int
    data: List[EmployeeAvailability]

class EmployeePreferencesResponse(BaseModel):
    """
    Standard success response model for creating an employee.
    Wraps the employee data in a standard message/code envelope.
    """
    status: str
    code: int
    data: List[EmployeePreferences]

class EmployeesResponse(BaseModel):
    """
    Standard success response model for creating an employee.
    Wraps the employee data in a standard message/code envelope.
    """
    status: str
    code: int
    data: List[EmployeeInternalResponse]


class EmployeeCreate(BaseModel):
    name: str
    email_address: EmailStr
    designation: Optional[str] = None
    location: Optional[str] = None
    building_name: Optional[str] = None
    floor: Optional[str] = None
    lob: Optional[str] = None
    workdays: Optional[str] = None
    managers: Optional[str] = None
    it_tags: Optional[str] = None
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None
    external_employee_id: Optional[str] = None
    role_ids: Optional[List[str]] = None
    # NEW: assign campaigns during creation
    campaign_ids: Optional[List[str]] = None
    # Optional legacy single campaign id—will be merged into campaign_ids if present
    campaign_id: Optional[str] = None

class EmployeeCreateBulk(BaseModel):
    employees: List[EmployeeCreate]


class EmployeeUpdate(BaseModel):
    name: Optional[str] = None
    email_address: Optional[EmailStr] = None
    location: Optional[str] = None
    building_name: Optional[str] = None
    designation: Optional[str] = None
    campaign: Optional[int] = None
    floor: Optional[str] = None
    lob: Optional[str] = None
    workdays: Optional[str] = None
    managers: Optional[str] = None
    it_tags: Optional[str] = None
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    external_employee_id: Optional[str] = None
    access_token: Optional[str] = None
    token_type: Optional[str] = None
    expires_in: Optional[int] = None
    password: Optional[str] = None  # Bcrypt hash
    role_ids: Optional[List[str]] = None  # Changed from role_id to role_ids for many-to-many
    campaign_ids: Optional[List[str]] = None  # Campaign assignments

class EmployeeDeleteResponse(BaseModel):
    """
    Standard success response model for deleting an employee.
    """
    status: str
    code: int
    message: str

# class User(BaseModel):
#     id: str
#     email: EmailStr
#     name: str
#     role: UserRole
#     department: str
#     created_at: datetime
#     updated_at: datetime

class ForgotPasswordRequest(BaseModel):
    """Schema for forgot password request"""
    email_address: EmailStr

class ForgotPasswordResponse(BaseModel):
    """Schema for forgot password response"""
    status: str
    code: int
    message: str
    data: Optional[dict] = None

class ResetPasswordRequest(BaseModel):
    """Schema for reset password with OTP"""
    email_address: EmailStr
    otp: str
    new_password: str

class ResetPasswordResponse(BaseModel):
    """Schema for reset password response"""
    status: str
    code: int
    message: str

class ChangePasswordRequest(BaseModel):
    """Schema for change password request"""
    current_password: str
    new_password: str
    confirm_password: str

class ChangePasswordResponse(BaseModel):
    """Schema for change password response"""
    status: str
    code: int
    message: str

class OTPVerificationRequest(BaseModel):
    """Schema for OTP verification"""
    email_address: EmailStr
    otp: str

class OTPVerificationResponse(BaseModel):
    """Schema for OTP verification response"""
    status: str
    code: int
    message: str
    is_valid: bool

class PasswordStrengthResponse(BaseModel):
    """Schema for password strength check response"""
    status: str
    code: int
    is_strong: bool
    issues: List[str]
    suggestions: List[str]
