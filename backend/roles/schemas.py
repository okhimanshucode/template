from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class RoleBase(BaseModel):
    role_name: str
    role: Optional[str] = None
    description: Optional[str] = None

class RoleCreate(RoleBase):
    pass

class RoleUpdate(RoleBase):
    role_name: Optional[str] = None
    role: Optional[str] = None

class Role(RoleBase):
    role_id: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class UserRoleBase(BaseModel):
    user_id: str
    role_id: str

class UserRoleCreate(UserRoleBase):
    pass

class UserRole(UserRoleBase):
    id: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class EmployeeRoleInfo(BaseModel):
    employee_id: str
    employee_name: str
    email: str
    role_id: str
    role_name: str
    role: Optional[str] = None
    department: Optional[str] = None
    designation: Optional[str] = None

class RoleAssignmentRequest(BaseModel):
    user_id: str
    role_id: str

class RoleAssignmentResponse(BaseModel):
    message: str
    user_role: UserRole

class BulkRoleAssignmentRequest(BaseModel):
    assignments: List[RoleAssignmentRequest]

class RoleSummary(BaseModel):
    role_id: str
    role_name: str
    role: Optional[str] = None
    employee_count: int
