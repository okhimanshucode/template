"""
Audit Trail Decorator

This module provides a decorator for automatically logging audit trails for any function.
It can be used to ensure all CRUD operations are properly logged without manual intervention.
"""

from functools import wraps
from typing import Optional, Any, Dict, Callable
from audit.services import log_audit_trail
import inspect
import json

def audit_action(action_type: str, entity_type: str, 
                 get_entity_id: Optional[Callable] = None,
                 get_old_value: Optional[Callable] = None,
                 get_new_value: Optional[Callable] = None,
                 get_employee_id: Optional[Callable] = None):
    """
    Decorator to automatically log audit trails for any function
    
    Args:
        action_type: CREATE, READ, UPDATE, DELETE, LOGIN, LOGOUT
        entity_type: employees, rotations, campaigns, etc.
        get_entity_id: Function to extract entity ID from function args/kwargs
        get_old_value: Function to extract old value before operation (for updates/deletes)
        get_new_value: Function to extract new value after operation
        get_employee_id: Function to extract employee ID from function args/kwargs
    
    Usage:
        @audit_action("CREATE", "employees", 
                     get_entity_id=lambda result, *args, **kwargs: result.get('id') if result else None,
                     get_new_value=lambda result, *args, **kwargs: result)
        def create_employee(employee_data, logged_by_employee_id=None):
            # ... implementation
            pass
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Extract employee ID
            employee_id = None
            if get_employee_id:
                employee_id = get_employee_id(*args, **kwargs)
            elif 'logged_by_employee_id' in kwargs:
                employee_id = kwargs['logged_by_employee_id']
            elif 'current_employee' in kwargs:
                employee_id = kwargs['current_employee'].get('id')
            
            # Extract entity ID if function provided
            entity_id = None
            if get_entity_id:
                entity_id = get_entity_id(*args, **kwargs)
            
            # Get old value if function provided (for updates/deletes)
            old_value = None
            if get_old_value and action_type in ['UPDATE', 'DELETE']:
                old_value = get_old_value(*args, **kwargs)
            
            try:
                # Execute the original function
                result = func(*args, **kwargs)
                
                # Get new value if function provided
                new_value = None
                if get_new_value:
                    new_value = get_new_value(result, *args, **kwargs)
                
                # Log the audit trail
                if employee_id:
                    log_audit_trail(
                        employee_id=employee_id,
                        action_type=action_type,
                        entity_type=entity_type,
                        entity_id=entity_id,
                        old_value=old_value,
                        new_value=new_value
                    )
                
                return result
                
            except Exception as e:
                # Log failed operations too
                if employee_id:
                    log_audit_trail(
                        employee_id=employee_id,
                        action_type=f"{action_type}_FAILED",
                        entity_type=entity_type,
                        entity_id=entity_id,
                        old_value=old_value,
                        new_value={"error": str(e)}
                    )
                raise e
                
        return wrapper
    return decorator

# Helper functions for common entity ID extraction patterns
def extract_first_arg_as_entity_id(*args, **kwargs):
    """Extract the first argument as entity ID (common pattern for entity operations)"""
    return args[0] if args else None

def extract_result_id(result, *args, **kwargs):
    """Extract ID from result object (common pattern for create operations)"""
    if not result:
        return None
    
    # Handle Pydantic models
    if hasattr(result, 'dict') and callable(getattr(result, 'dict', None)):
        try:
            result_dict = result.dict()
            return result_dict.get('id') or result_dict.get('rotation_id') or result_dict.get('campaign_id')
        except:
            pass
    
    # Handle Pydantic v2 models
    if hasattr(result, 'model_dump') and callable(getattr(result, 'model_dump', None)):
        try:
            result_dict = result.model_dump()
            return result_dict.get('id') or result_dict.get('rotation_id') or result_dict.get('campaign_id')
        except:
            pass
    
    # Handle dictionaries
    if isinstance(result, dict):
        return result.get('id') or result.get('rotation_id') or result.get('campaign_id')
    
    # Handle objects with attributes
    if hasattr(result, 'id'):
        return result.id
    if hasattr(result, 'rotation_id'):
        return result.rotation_id
    if hasattr(result, 'campaign_id'):
        return result.campaign_id
    
    return None

def extract_employee_id_from_kwargs(*args, **kwargs):
    """Extract employee ID from logged_by_employee_id parameter"""
    return kwargs.get('logged_by_employee_id')

def extract_old_value_by_id(entity_type: str, entity_id: str):
    """Factory function to create a function that fetches old value by entity ID"""
    def get_old_value(*args, **kwargs):
        # This would need to be implemented based on the entity type
        # For now, return None - implement specific logic in each module
        return None
    return get_old_value

# Example usage patterns
def create_audit_decorator(entity_type: str):
    """Factory function to create audit decorators for specific entity types"""
    
    def create_decorator(action_type: str, 
                         get_entity_id: Optional[Callable] = None,
                         get_old_value: Optional[Callable] = None,
                         get_new_value: Optional[Callable] = None,
                         get_employee_id: Optional[Callable] = None):
        return audit_action(
            action_type=action_type,
            entity_type=entity_type,
            get_entity_id=get_entity_id,
            get_old_value=get_old_value,
            get_new_value=get_new_value,
            get_employee_id=get_employee_id
        )
    
    return create_decorator

# Pre-configured decorators for common entity types
audit_employee = create_audit_decorator("employees")
audit_rotation = create_audit_decorator("rotations")
audit_campaign = create_audit_decorator("campaigns")
audit_shift_code = create_audit_decorator("shift_codes")
audit_absence_type = create_audit_decorator("absence_types")
audit_employee_rotation = create_audit_decorator("employee_rotations")

# Example usage:
"""
# For employee operations
@audit_employee("CREATE", 
                get_entity_id=extract_result_id,
                get_new_value=lambda result, *args, **kwargs: result,
                get_employee_id=extract_employee_id_from_kwargs)
def create_employee(employee_data, logged_by_employee_id=None):
    # ... implementation
    pass

# For rotation operations
@audit_rotation("UPDATE",
                get_entity_id=extract_first_arg_as_entity_id,
                get_old_value=lambda *args, **kwargs: get_rotation_by_id(args[0]),
                get_new_value=lambda result, *args, **kwargs: result,
                get_employee_id=extract_employee_id_from_kwargs)
def update_rotation(rotation_id, updates, logged_by_employee_id=None):
    # ... implementation
    pass
"""
