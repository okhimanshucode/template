"""
Activity Logger Utility

This module provides utility functions for logging activities throughout the application.
It can be used to manually log activities when the middleware doesn't capture everything.
"""

from typing import Optional, Any, Dict
from audit.services import log_audit_trail

def log_employee_action(employee_id: str, action_type: str, entity_type: str, 
                       entity_id: Optional[str] = None, old_value: Any = None, 
                       new_value: Any = None, ip_address: Optional[str] = None, 
                       user_agent: Optional[str] = None) -> bool:
    """
    Log an employee action with all relevant details
    
    Args:
        employee_id: ID of the employee performing the action
        action_type: Type of action (CREATE, READ, UPDATE, DELETE, LOGIN, LOGOUT)
        entity_type: Type of entity being affected
        entity_id: ID of the entity being affected (optional)
        old_value: Previous value of the entity (optional)
        new_value: New value of the entity (optional)
        ip_address: IP address of the employee (optional)
        user_agent: User agent string (optional)
    
    Returns:
        bool: True if logging was successful, False otherwise
    """
    return log_audit_trail(
        employee_id=employee_id,
        action_type=action_type,
        entity_type=entity_type,
        entity_id=entity_id,
        old_value=old_value,
        new_value=new_value,
        ip_address=ip_address,
        user_agent=user_agent
    )

def log_create(employee_id: str, entity_type: str, entity_id: str, 
               new_value: Any = None, ip_address: Optional[str] = None, 
               user_agent: Optional[str] = None) -> bool:
    """Log a create action"""
    return log_employee_action(
        employee_id=employee_id,
        action_type="CREATE",
        entity_type=entity_type,
        entity_id=entity_id,
        new_value=new_value,
        ip_address=ip_address,
        user_agent=user_agent
    )

def log_update(employee_id: str, entity_type: str, entity_id: str, 
               old_value: Any = None, new_value: Any = None, 
               ip_address: Optional[str] = None, user_agent: Optional[str] = None) -> bool:
    """Log an update action"""
    return log_employee_action(
        employee_id=employee_id,
        action_type="UPDATE",
        entity_type=entity_type,
        entity_id=entity_id,
        old_value=old_value,
        new_value=new_value,
        ip_address=ip_address,
        user_agent=user_agent
    )

def log_delete(employee_id: str, entity_type: str, entity_id: str, 
               old_value: Any = None, ip_address: Optional[str] = None, 
               user_agent: Optional[str] = None) -> bool:
    """Log a delete action"""
    return log_employee_action(
        employee_id=employee_id,
        action_type="DELETE",
        entity_type=entity_type,
        entity_id=entity_id,
        old_value=old_value,
        ip_address=ip_address,
        user_agent=user_agent
    )

def log_read(employee_id: str, entity_type: str, entity_id: str, 
             ip_address: Optional[str] = None, user_agent: Optional[str] = None) -> bool:
    """Log a read action"""
    return log_employee_action(
        employee_id=employee_id,
        action_type="READ",
        entity_type=entity_type,
        entity_id=entity_id,
        ip_address=ip_address,
        user_agent=user_agent
    )

def log_login(employee_id: str, ip_address: Optional[str] = None, 
              user_agent: Optional[str] = None) -> bool:
    """Log a login action"""
    return log_employee_action(
        employee_id=employee_id,
        action_type="LOGIN",
        entity_type="auth",
        ip_address=ip_address,
        user_agent=user_agent
    )

def log_logout(employee_id: str, ip_address: Optional[str] = None, 
               user_agent: Optional[str] = None) -> bool:
    """Log a logout action"""
    return log_employee_action(
        employee_id=employee_id,
        action_type="LOGOUT",
        entity_type="auth",
        ip_address=ip_address,
        user_agent=user_agent
    )

# Context manager for logging activities with automatic cleanup
class ActivityLogger:
    """Context manager for logging activities with automatic error handling"""
    
    def __init__(self, employee_id: str, action_type: str, entity_type: str, 
                 entity_id: Optional[str] = None, ip_address: Optional[str] = None, 
                 user_agent: Optional[str] = None):
        self.employee_id = employee_id
        self.action_type = action_type
        self.entity_type = entity_type
        self.entity_id = entity_id
        self.ip_address = ip_address
        self.user_agent = user_agent
        self.success = False
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        # Log the activity regardless of success/failure
        try:
            log_employee_action(
                employee_id=self.employee_id,
                action_type=self.action_type,
                entity_type=self.entity_type,
                entity_id=self.entity_id,
                ip_address=self.ip_address,
                user_agent=self.user_agent
            )
            self.success = True
        except Exception as e:
            print(f"Error logging activity: {e}")
            self.success = False
    
    def log_with_values(self, old_value: Any = None, new_value: Any = None):
        """Log activity with specific old and new values"""
        try:
            return log_employee_action(
                employee_id=self.employee_id,
                action_type=self.action_type,
                entity_type=self.entity_type,
                entity_id=self.entity_id,
                old_value=old_value,
                new_value=new_value,
                ip_address=self.ip_address,
                user_agent=self.user_agent
            )
        except Exception as e:
            print(f"Error logging activity with values: {e}")
            return False 