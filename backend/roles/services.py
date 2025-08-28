from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid
from core.sql_connection import select_query, insert_query, update_query, delete_query
from . import schemas

def get_all_roles() -> List[Dict[str, Any]]:
    """Get all roles"""
    try:
        query = "SELECT * FROM roles ORDER BY role_name"
        results = select_query(query)
        return results or []
    except Exception as e:
        print(f"Error fetching roles: {e}")
        return []

def get_role_by_id(role_id: str) -> Optional[Dict[str, Any]]:
    """Get role by ID"""
    try:
        query = "SELECT * FROM roles WHERE role_id = %s"
        results = select_query(query, (role_id,))
        return results[0] if results else None
    except Exception as e:
        print(f"Error fetching role: {e}")
        return None

def get_role_by_name(role_name: str) -> Optional[Dict[str, Any]]:
    """Get role by name"""
    try:
        query = "SELECT * FROM roles WHERE role_name = %s"
        results = select_query(query, (role_name,))
        return results[0] if results else None
    except Exception as e:
        print(f"Error fetching role by name: {e}")
        return None

def create_role(role_data: schemas.RoleCreate) -> Optional[Dict[str, Any]]:
    """Create a new role"""
    try:
        role_id = str(uuid.uuid4())
        
        sql = """
            INSERT INTO roles (role_id, role_name, role, description, created_at, updated_at)
            VALUES (%s, %s, %s, %s, NOW(), NOW())
            RETURNING *
        """
        values = (
            role_id,
            role_data.role_name,
            role_data.role,
            role_data.description
        )
        
        results = insert_query(sql, values)
        return results[0] if results else None
    except Exception as e:
        print(f"Error creating role: {e}")
        return None

def update_role(role_id: str, role_data: schemas.RoleUpdate) -> Optional[Dict[str, Any]]:
    """Update an existing role"""
    try:
        # Build dynamic update query
        update_fields = []
        values = []
        
        if role_data.role_name is not None:
            update_fields.append("role_name = %s")
            values.append(role_data.role_name)
        
        if role_data.role is not None:
            update_fields.append("role = %s")
            values.append(role_data.role)
        
        if role_data.description is not None:
            update_fields.append("description = %s")
            values.append(role_data.description)
        
        if not update_fields:
            return get_role_by_id(role_id)
        
        update_fields.append("updated_at = NOW()")
        values.append(role_id)
        
        sql = f"UPDATE roles SET {', '.join(update_fields)} WHERE role_id = %s RETURNING *"
        
        results = update_query(sql, values)
        return results[0] if results else None
    except Exception as e:
        print(f"Error updating role: {e}")
        return None

def delete_role(role_id: str) -> bool:
    """Delete a role"""
    try:
        # Check if role is assigned to any users
        check_query = "SELECT COUNT(*) FROM user_roles WHERE role_id = %s"
        check_results = select_query(check_query, (role_id,))
        
        if check_results and check_results[0]['count'] > 0:
            print(f"Cannot delete role {role_id} - it is assigned to users")
            return False
        
        sql = "DELETE FROM roles WHERE role_id = %s"
        results = delete_query(sql, (role_id,))
        return results is not None
    except Exception as e:
        print(f"Error deleting role: {e}")
        return False

def get_user_roles(user_id: str) -> List[Dict[str, Any]]:
    """Get all roles assigned to a user"""
    try:
        query = """
            SELECT r.*, ur.created_at as assigned_at
            FROM user_roles ur
            JOIN roles r ON ur.role_id = r.role_id
            WHERE ur.user_id = %s
            ORDER BY r.role_name
        """
        results = select_query(query, (user_id,))
        return results or []
    except Exception as e:
        print(f"Error fetching user roles: {e}")
        return []

def assign_role_to_user(user_id: str, role_id: str) -> Optional[Dict[str, Any]]:
    """Assign a role to a user"""
    try:
        # Check if assignment already exists
        existing_query = "SELECT * FROM user_roles WHERE user_id = %s AND role_id = %s"
        existing_results = select_query(existing_query, (user_id, role_id))
        
        if existing_results:
            print(f"Role {role_id} already assigned to user {user_id}")
            return existing_results[0]
        
        assignment_id = str(uuid.uuid4())
        
        sql = """
            INSERT INTO user_roles (id, user_id, role_id, created_at)
            VALUES (%s, %s, %s, NOW())
            RETURNING *
        """
        values = (assignment_id, user_id, role_id)
        
        results = insert_query(sql, values)
        return results[0] if results else None
    except Exception as e:
        print(f"Error assigning role: {e}")
        return None

def remove_role_from_user(user_id: str, role_id: str) -> bool:
    """Remove a role from a user"""
    try:
        sql = "DELETE FROM user_roles WHERE user_id = %s AND role_id = %s"
        results = delete_query(sql, (user_id, role_id))
        return results is not None
    except Exception as e:
        print(f"Error removing role: {e}")
        return False

def get_employees_by_role(role_id: str) -> List[Dict[str, Any]]:
    """Get all employees assigned to a specific role"""
    try:
        query = """
            SELECT 
                e.id, e.name, e.email_address, e.department, e.designation,
                ur.created_at as role_assigned_at
            FROM user_roles ur
            JOIN employees e ON ur.user_id = e.id
            WHERE ur.role_id = %s
            ORDER BY e.name
        """
        results = select_query(query, (role_id,))
        return results or []
    except Exception as e:
        print(f"Error fetching employees by role: {e}")
        return []

def get_role_summary() -> List[Dict[str, Any]]:
    """Get summary of all roles with employee counts"""
    try:
        query = """
            SELECT 
                r.role_id,
                r.role_name,
                r.role,
                COUNT(ur.user_id) as employee_count
            FROM roles r
            LEFT JOIN user_roles ur ON r.role_id = ur.role_id
            GROUP BY r.role_id, r.role_name, r.role
            ORDER BY r.role_name
        """
        results = select_query(query)
        return results or []
    except Exception as e:
        print(f"Error fetching role summary: {e}")
        return []

def bulk_assign_roles(assignments: List[schemas.RoleAssignmentRequest]) -> List[Dict[str, Any]]:
    """Bulk assign roles to multiple users"""
    try:
        results = []
        for assignment in assignments:
            result = assign_role_to_user(assignment.user_id, assignment.role_id)
            if result:
                results.append(result)
        return results
    except Exception as e:
        print(f"Error in bulk role assignment: {e}")
        return []
