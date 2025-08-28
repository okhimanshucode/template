from fastapi import APIRouter, HTTPException, Depends
from typing import List
from . import schemas, services
from auth.dependencies import get_current_employee

router = APIRouter(prefix="/api/v1/roles", tags=["roles"])

@router.get("/", response_model=List[schemas.Role])
async def get_all_roles():
    """Get all roles"""
    try:
        roles = services.get_all_roles()
        return roles
    except Exception as e:
        print(f"Error fetching roles: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch roles")

@router.get("/{role_id}", response_model=schemas.Role)
async def get_role(role_id: str):
    """Get role by ID"""
    try:
        role = services.get_role_by_id(role_id)
        if not role:
            raise HTTPException(status_code=404, detail="Role not found")
        return role
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error fetching role: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch role")

@router.post("/", response_model=schemas.Role)
async def create_role(
    role_data: schemas.RoleCreate,
    current_employee: dict = Depends(get_current_employee)
):
    """Create a new role (admin only)"""
    try:
        # Check if current user has admin privileges
        if current_employee.get("role") not in ["admin", "administrator"]:
            raise HTTPException(
                status_code=403,
                detail="Only administrators can create roles"
            )
        
        role = services.create_role(role_data)
        if not role:
            raise HTTPException(status_code=500, detail="Failed to create role")
        return role
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error creating role: {e}")
        raise HTTPException(status_code=500, detail="Failed to create role")

@router.put("/{role_id}", response_model=schemas.Role)
async def update_role(
    role_id: str,
    role_data: schemas.RoleUpdate,
    current_employee: dict = Depends(get_current_employee)
):
    """Update an existing role (admin only)"""
    try:
        # Check if current user has admin privileges
        if current_employee.get("role") not in ["admin", "administrator"]:
            raise HTTPException(
                status_code=403,
                detail="Only administrators can update roles"
            )
        
        role = services.update_role(role_id, role_data)
        if not role:
            raise HTTPException(status_code=404, detail="Role not found")
        return role
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error updating role: {e}")
        raise HTTPException(status_code=500, detail="Failed to update role")

@router.delete("/{role_id}")
async def delete_role(
    role_id: str,
    current_employee: dict = Depends(get_current_employee)
):
    """Delete a role (admin only)"""
    try:
        # Check if current user has admin privileges
        if current_employee.get("role") not in ["admin", "administrator"]:
            raise HTTPException(
                status_code=403,
                detail="Only administrators can delete roles"
            )
        
        success = services.delete_role(role_id)
        if not success:
            raise HTTPException(
                status_code=400,
                detail="Cannot delete role - it may be assigned to users"
            )
        return {"message": "Role deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error deleting role: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete role")

@router.get("/user/{user_id}", response_model=List[schemas.Role])
async def get_user_roles(user_id: str):
    """Get all roles assigned to a specific user"""
    try:
        roles = services.get_user_roles(user_id)
        return roles
    except Exception as e:
        print(f"Error fetching user roles: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch user roles")

@router.post("/assign", response_model=schemas.RoleAssignmentResponse)
async def assign_role(
    assignment: schemas.RoleAssignmentRequest,
    current_employee: dict = Depends(get_current_employee)
):
    """Assign a role to a user (admin only)"""
    try:
        # Check if current user has admin privileges
        if current_employee.get("role") not in ["admin", "administrator"]:
            raise HTTPException(
                status_code=403,
                detail="Only administrators can assign roles"
            )
        
        user_role = services.assign_role_to_user(assignment.user_id, assignment.role_id)
        if not user_role:
            raise HTTPException(status_code=500, detail="Failed to assign role")
        
        return {
            "message": "Role assigned successfully",
            "user_role": user_role
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error assigning role: {e}")
        raise HTTPException(status_code=500, detail="Failed to assign role")

@router.delete("/assign/{user_id}/{role_id}")
async def remove_role(
    user_id: str,
    role_id: str,
    current_employee: dict = Depends(get_current_employee)
):
    """Remove a role from a user (admin only)"""
    try:
        # Check if current user has admin privileges
        if current_employee.get("role") not in ["admin", "administrator"]:
            raise HTTPException(
                status_code=403,
                detail="Only administrators can remove roles"
            )
        
        success = services.remove_role_from_user(user_id, role_id)
        if not success:
            raise HTTPException(status_code=404, detail="Role assignment not found")
        
        return {"message": "Role removed successfully"}
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error removing role: {e}")
        raise HTTPException(status_code=500, detail="Failed to remove role")

@router.get("/{role_id}/employees")
async def get_employees_by_role(role_id: str):
    """Get all employees assigned to a specific role"""
    try:
        employees = services.get_employees_by_role(role_id)
        return employees
    except Exception as e:
        print(f"Error fetching employees by role: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch employees")

@router.get("/summary/overview")
async def get_role_summary():
    """Get summary of all roles with employee counts"""
    try:
        summary = services.get_role_summary()
        return summary
    except Exception as e:
        print(f"Error fetching role summary: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch role summary")

@router.post("/bulk-assign")
async def bulk_assign_roles(
    assignments: schemas.BulkRoleAssignmentRequest,
    current_employee: dict = Depends(get_current_employee)
):
    """Bulk assign roles to multiple users (admin only)"""
    try:
        # Check if current user has admin privileges
        if current_employee.get("role") not in ["admin", "administrator"]:
            raise HTTPException(
                status_code=403,
                detail="Only administrators can perform bulk role assignments"
            )
        
        results = services.bulk_assign_roles(assignments.assignments)
        return {
            "message": f"Successfully assigned {len(results)} roles",
            "assignments": results
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in bulk role assignment: {e}")
        raise HTTPException(status_code=500, detail="Failed to perform bulk role assignment")
