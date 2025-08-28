import json
import uuid
from typing import List, Optional, Dict, Any
from datetime import datetime
from core.sql_connection import select_query, insert_query

def serialize_value(value):
    """Serialize a value to JSON string, handling any type of object automatically"""
    if value is None:
        return None
    
    def make_serializable(obj):
        """Recursively convert any object to JSON serializable format"""
        try:
            # Try direct JSON serialization first
            json.dumps(obj)
            return obj
        except (TypeError, ValueError):
            pass
        
        # Handle common types that can't be directly serialized
        try:
            # Import required modules
            from decimal import Decimal
            from uuid import UUID
            from datetime import datetime, date, time
            
            # Handle Decimal objects first (most specific)
            if isinstance(obj, Decimal):
                return float(obj)
            
            # Handle UUID objects
            if isinstance(obj, UUID):
                return str(obj)
            
            # Handle datetime objects
            if isinstance(obj, datetime):
                return obj.isoformat()
            
            # Handle date objects
            if isinstance(obj, date):
                return obj.isoformat()
            
            # Handle time objects
            if isinstance(obj, time):
                return obj.isoformat()
            
            # Handle other objects with isoformat method
            if hasattr(obj, 'isoformat') and callable(getattr(obj, 'isoformat', None)):
                return obj.isoformat()
            
            # Handle other objects with strftime method
            if hasattr(obj, 'strftime') and callable(getattr(obj, 'strftime', None)):
                return obj.strftime('%Y-%m-%d')
            
            # Handle other UUID-like objects
            if hasattr(obj, 'hex'):
                return str(obj)
            
            # Handle other Decimal-like objects
            if hasattr(obj, 'as_tuple') and hasattr(obj, 'quantize'):
                return float(obj)
            
            # Handle Pydantic models
            if hasattr(obj, 'dict') and callable(getattr(obj, 'dict', None)):
                return obj.dict()
            
            # Handle Pydantic v2 models
            if hasattr(obj, 'model_dump') and callable(getattr(obj, 'model_dump', None)):
                return obj.model_dump()
            
            # Handle objects with to_dict method
            if hasattr(obj, 'to_dict') and callable(getattr(obj, 'to_dict', None)):
                return obj.to_dict()
            
            # Handle objects with __dict__
            if hasattr(obj, '__dict__'):
                return obj.__dict__
            
            # Handle lists and tuples
            if isinstance(obj, (list, tuple)):
                return [make_serializable(item) for item in obj]
            
            # Handle dictionaries
            if isinstance(obj, dict):
                return {key: make_serializable(val) for key, val in obj.items()}
            
            # Fallback to string representation
            return str(obj)
            
        except Exception:
            # Ultimate fallback
            return str(obj)
    
    # Convert the value to serializable format
    serializable_value = make_serializable(value)
    
    # Now try to serialize to JSON
    try:
        return json.dumps(serializable_value)
    except Exception as e:
        # If all else fails, return a string representation
        print(f"Warning: Could not serialize value to JSON: {e}")
        return json.dumps(str(serializable_value))

def log_audit_trail(employee_id: str, action_type: str, entity_type: str, entity_id: Optional[str] = None, 
                   old_value: Any = None, new_value: Any = None, ip_address: Optional[str] = None, 
                   user_agent: Optional[str] = None) -> bool:
    """
    Log an audit trail entry
    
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
    try:
        # Generate unique ID for the audit trail entry
        log_id = str(uuid.uuid4())
        
        query = """
            INSERT INTO audit_trail (id, employee_id, action_type, entity_type, entity_id, old_value, new_value, ip_address, user_agent)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        values = (
            log_id,
            str(employee_id) if employee_id is not None else None,
            action_type,
            entity_type,
            str(entity_id) if entity_id is not None else None,
            serialize_value(old_value),
            serialize_value(new_value),
            ip_address,
            user_agent
        )
        return insert_query(query, values)
    except Exception as e:
        print(f"Error logging audit trail: {e}")
        return False

def get_audit_trail(filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
    """Get audit trail entries with optional filtering"""
    try:
        base_query = "SELECT * FROM audit_trail WHERE 1=1"
        values = []
        
        if filters:
            if filters.get('employee_id'):
                base_query += " AND employee_id = %s"
                values.append(filters['employee_id'])
            
            if filters.get('action_type'):
                base_query += " AND action_type = %s"
                values.append(filters['action_type'])
            
            if filters.get('entity_type'):
                base_query += " AND entity_type = %s"
                values.append(filters['entity_type'])
            
            if filters.get('entity_id'):
                base_query += " AND entity_id = %s"
                values.append(filters['entity_id'])
            
            if filters.get('start_date'):
                base_query += " AND created_at >= %s"
                values.append(filters['start_date'])
            
            if filters.get('end_date'):
                base_query += " AND created_at <= %s"
                values.append(filters['end_date'])
        
        # Add ordering and limits
        base_query += " ORDER BY created_at DESC"
        
        if filters and filters.get('limit'):
            base_query += f" LIMIT {filters['limit']}"
        else:
            base_query += " LIMIT 100"
        
        if filters and filters.get('offset'):
            base_query += f" OFFSET {filters['offset']}"
        
        results = select_query(base_query, tuple(values) if values else None)
        return results
    except Exception as e:
        print(f"Error fetching audit trail: {e}")
        return []

def get_audit_trail_with_employee_details(filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
    """Get audit trail entries with employee details and optional filtering"""
    try:
        base_query = (
            "SELECT at.*, e.name as employee_name, e.email_address as employee_email "
            "FROM audit_trail at "
            "LEFT JOIN employees e ON at.employee_id = e.id "
            "WHERE 1=1"
        )
        values = []
        
        if filters:
            if filters.get('employee_id'):
                base_query += " AND at.employee_id = %s"
                values.append(filters['employee_id'])
            
            if filters.get('action_type'):
                base_query += " AND at.action_type = %s"
                values.append(filters['action_type'])
            
            if filters.get('entity_type'):
                base_query += " AND at.entity_type = %s"
                values.append(filters['entity_type'])
            
            if filters.get('entity_id'):
                base_query += " AND at.entity_id = %s"
                values.append(filters['entity_id'])
            
            if filters.get('start_date'):
                base_query += " AND at.created_at >= %s"
                values.append(filters['start_date'])
            
            if filters.get('end_date'):
                base_query += " AND at.created_at <= %s"
                values.append(filters['end_date'])
        
        # Add ordering and limits
        base_query += " ORDER BY at.created_at DESC"
        
        if filters and filters.get('limit'):
            base_query += f" LIMIT {filters['limit']}"
        else:
            base_query += " LIMIT 100"
        
        if filters and filters.get('offset'):
            base_query += f" OFFSET {filters['offset']}"
        
        results = select_query(base_query, tuple(values) if values else None)
        return results
    except Exception as e:
        print(f"Error fetching audit trail with employee details: {e}")
        return []

def get_audit_trail_by_id(log_id: str) -> Optional[Dict[str, Any]]:
    """Get specific audit trail entry by ID with employee details"""
    try:
        query = (
            "SELECT at.*, e.name as employee_name, e.email_address as employee_email "
            "FROM audit_trail at "
            "LEFT JOIN employees e ON at.employee_id = e.id "
            "WHERE at.id = %s"
        )
        results = select_query(query, (log_id,))
        return results[0] if results else None
    except Exception as e:
        print(f"Error fetching audit trail by ID: {e}")
        return None

def get_last_action_for_entity(entity_type: str, entity_id: str) -> Optional[Dict[str, Any]]:
    """Return the most recent audit entry for a given entity with employee details."""
    try:
        query = (
            "SELECT at.id, at.employee_id, at.action_type, at.entity_type, at.entity_id, "
            "at.old_value, at.new_value, at.ip_address, at.user_agent, at.created_at, "
            "e.name as employee_name, e.email_address as employee_email "
            "FROM audit_trail at "
            "LEFT JOIN employees e ON at.employee_id = e.id "
            "WHERE at.entity_type = %s AND at.entity_id = %s "
            "ORDER BY at.created_at DESC LIMIT 1"
        )
        rows = select_query(query, (entity_type, entity_id))
        return rows[0] if rows else None
    except Exception as e:
        print(f"Error fetching last action for entity: {e}")
        return None

def get_entity_change_history(entity_type: str, entity_id: str, limit: int = 10) -> List[Dict[str, Any]]:
    """Return recent change history for an entity with employee details. Results are newest-first."""
    try:
        query = (
            "SELECT at.id, at.employee_id, at.action_type, at.entity_type, at.entity_id, "
            "at.old_value, at.new_value, at.ip_address, at.user_agent, at.created_at, "
            "e.name as employee_name, e.email_address as employee_email "
            "FROM audit_trail at "
            "LEFT JOIN employees e ON at.employee_id = e.id "
            "WHERE at.entity_type = %s AND at.entity_id = %s "
            "ORDER BY at.created_at DESC LIMIT %s"
        )
        rows = select_query(query, (entity_type, entity_id, limit))
        return rows or []
    except Exception as e:
        print(f"Error fetching entity change history: {e}")
        return []

def get_employee_audit_summary(employee_id: str, days: int = 30) -> Dict[str, Any]:
    """Get audit summary for a specific employee"""
    try:
        # Get total actions for the employee
        total_query = """
            SELECT COUNT(*) as total_actions
            FROM audit_trail 
            WHERE employee_id = %s 
            AND created_at >= NOW() - INTERVAL '%s days'
        """
        total_results = select_query(total_query, (employee_id, days))
        total_actions = total_results[0]['total_actions'] if total_results else 0
        
        # Get actions by type
        action_query = """
            SELECT action_type, COUNT(*) as count
            FROM audit_trail 
            WHERE employee_id = %s 
            AND created_at >= NOW() - INTERVAL '%s days'
            GROUP BY action_type
            ORDER BY count DESC
        """
        action_results = select_query(action_query, (employee_id, days))
        actions_by_type = {row['action_type']: row['count'] for row in action_results}
        
        # Get actions by entity
        entity_query = """
            SELECT entity_type, COUNT(*) as count
            FROM audit_trail 
            WHERE employee_id = %s 
            AND created_at >= NOW() - INTERVAL '%s days'
            GROUP BY entity_type
            ORDER BY count DESC
        """
        entity_results = select_query(entity_query, (employee_id, days))
        actions_by_entity = {row['entity_type']: row['count'] for row in entity_results}
        
        # Get recent activities
        recent_query = """
            SELECT action_type, entity_type, entity_id, created_at
            FROM audit_trail 
            WHERE employee_id = %s 
            AND created_at >= NOW() - INTERVAL '%s days'
            ORDER BY created_at DESC
            LIMIT 10
        """
        recent_results = select_query(recent_query, (employee_id, days))
        
        return {
            'total_actions': total_actions,
            'actions_by_type': actions_by_type,
            'actions_by_entity': actions_by_entity,
            'recent_activities': recent_results
        }
    except Exception as e:
        print(f"Error fetching employee audit summary: {e}")
        return {}

def get_system_audit_summary(days: int = 30) -> Dict[str, Any]:
    """Get system-wide audit summary"""
    try:
        # Get total actions
        total_query = """
            SELECT COUNT(*) as total_actions
            FROM audit_trail 
            WHERE created_at >= NOW() - INTERVAL '%s days'
        """
        total_results = select_query(total_query, (days,))
        total_actions = total_results[0]['total_actions'] if total_results else 0
        
        # Get actions by type
        action_query = """
            SELECT action_type, COUNT(*) as count
            FROM audit_trail 
            WHERE created_at >= NOW() - INTERVAL '%s days'
            GROUP BY action_type
            ORDER BY count DESC
        """
        action_results = select_query(action_query, (days,))
        actions_by_type = {row['action_type']: row['count'] for row in action_results}
        
        # Get actions by entity
        entity_query = """
            SELECT entity_type, COUNT(*) as count
            FROM audit_trail 
            WHERE created_at >= NOW() - INTERVAL '%s days'
            GROUP BY entity_type
            ORDER BY count DESC
        """
        entity_results = select_query(entity_query, (days,))
        actions_by_entity = {row['entity_type']: row['count'] for row in entity_results}
        
        # Get top employees by activity
        employee_query = """
            SELECT employee_id, COUNT(*) as count
            FROM audit_trail 
            WHERE created_at >= NOW() - INTERVAL '%s days'
            GROUP BY employee_id
            ORDER BY count DESC
            LIMIT 10
        """
        employee_results = select_query(employee_query, (days,))
        top_employees = [{'employee_id': row['employee_id'], 'count': row['count']} for row in employee_results]
        
        # Get recent activities
        recent_query = """
            SELECT employee_id, action_type, entity_type, entity_id, created_at
            FROM audit_trail 
            WHERE created_at >= NOW() - INTERVAL '%s days'
            ORDER BY created_at DESC
            LIMIT 20
        """
        recent_results = select_query(recent_query, (days,))
        
        return {
            'total_actions': total_actions,
            'actions_by_type': actions_by_type,
            'actions_by_entity': actions_by_entity,
            'top_employees': top_employees,
            'recent_activities': recent_results
        }
    except Exception as e:
        print(f"Error fetching system audit summary: {e}")
        return {}
