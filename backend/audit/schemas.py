from pydantic import BaseModel, Field
from typing import Optional, Any, Dict, List
from datetime import datetime
from enum import Enum

class ActionType(str, Enum):
    CREATE = "CREATE"
    READ = "READ"
    UPDATE = "UPDATE"
    DELETE = "DELETE"
    LOGIN = "LOGIN"
    LOGOUT = "LOGOUT"

class EntityType(str, Enum):
    # Core modules
    EMPLOYEES = "employees"
    SCHEDULES = "schedules"
    ROTATIONS = "rotations"
    EMPLOYEE_ROTATIONS = "employee_rotations"
    LEAVE_REQUESTS = "leave_requests"
    NOTIFICATIONS = "notifications"
    REPORTS = "reports"
    ANALYTICS = "analytics"
    
    # Activity and audit modules
    EMPLOYEE_ACTIVITIES = "employee_activities"
    ACTIVITY_CODES = "activity_codes"
    AUDIT_TRAIL = "audit_trail"
    
    # Auth and system
    AUTH = "auth"
    SYSTEM = "system"
    
    # Additional modules that might be added
    ATTENDANCE = "attendance"
    PAYROLL = "payroll"
    TRAINING = "training"
    PERFORMANCE = "performance"
    COMPLIANCE = "compliance"
    INTEGRATIONS = "integrations"
    SETTINGS = "settings"
    CONFIGURATION = "configuration"
    
    # Summary and reporting types
    EMPLOYEES_SUMMARY = "employees_summary"
    SCHEDULES_SUMMARY = "schedules_summary"
    ROTATIONS_SUMMARY = "rotations_summary"
    ACTIVITIES_SUMMARY = "activities_summary"
    SYSTEM_SUMMARY = "system_summary"
    
    # Generic fallback
    UNKNOWN = "unknown"

class AuditTrailBase(BaseModel):
    employee_id: str
    action_type: ActionType
    entity_type: str  # Changed from EntityType to str to allow any entity type
    entity_id: Optional[str] = None
    old_value: Optional[str] = None
    new_value: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None

class AuditTrailCreate(AuditTrailBase):
    pass

class AuditTrailResponse(AuditTrailBase):
    id: str
    created_at: datetime

class AuditTrailFilter(BaseModel):
    employee_id: Optional[str] = None
    action_type: Optional[ActionType] = None
    entity_type: Optional[str] = None  # Changed to str to allow any entity type
    entity_id: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    limit: Optional[int] = Field(default=100, ge=1, le=1000)
    offset: Optional[int] = Field(default=0, ge=0)

class AuditTrailSummary(BaseModel):
    total_actions: int
    actions_by_type: Dict[str, int]
    actions_by_entity: Dict[str, int]
    recent_activities: List[Dict[str, Any]]
