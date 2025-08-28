from fastapi import APIRouter, HTTPException, Depends, Request
from fastapi.security import OAuth2PasswordRequestForm
from jose import jwt, JWTError
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import uuid
from core.sql_connection import select_query, insert_query, update_query
from core.activity_logger import log_login, log_logout
from auth.dependencies import get_current_employee
from auth.utils import verify_password

router = APIRouter()

# Configuration
SECRET_KEY = "YOUR_SECRET_KEY_CHANGE_IN_PRODUCTION"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 hours

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_employee_credentials(email: str, password: str) -> Optional[Dict[str, Any]]:
    """
    Verify employee credentials, then return full employee info including roles.
    Returns None if email not found or password invalid.
    """
    try:
        # 1) Fetch only what's needed to verify
        q_pwd = """
            SELECT id, password
            FROM public.employees
            WHERE email_address = %s
            LIMIT 1
        """
        rows = select_query(q_pwd, (email,))
        if not rows:
            return None

        emp_id = rows[0]["id"]
        stored_hash = rows[0]["password"]
        if not stored_hash or not verify_password(password, stored_hash):
            return None

        # 2) Now fetch the full profile + roles
        q_profile = """
            SELECT
                e.*,
                rl.role_names,
                rl.role_name_list,
                rl.role_ids
            FROM public.employees e
            LEFT JOIN LATERAL (
                SELECT
                    COALESCE(STRING_AGG(DISTINCT r.role_name, ', '), '') AS role_names,
                    COALESCE(ARRAY_AGG(DISTINCT r.role_name), ARRAY[]::text[]) AS role_name_list,
                    COALESCE(ARRAY_AGG(DISTINCT r.role_id),  ARRAY[]::uuid[]) AS role_ids
                FROM public.user_roles ur
                JOIN public.roles r ON r.role_id = ur.role_id
                WHERE ur.user_id = e.id
            ) rl ON TRUE
            WHERE e.id = %s
        """
        prof_rows = select_query(q_profile, (emp_id,))
        if not prof_rows:
            return None

        emp = dict(prof_rows[0])  # copy so we can safely mutate

        # 3) Never return the password hash
        emp.pop("password", None)

        # 4) (Optional) provide a single "roles" field for convenience
        # Prefer array form in your API; keep string as legacy/readable
        emp["roles"] = {
            "names_csv": emp.pop("role_names", ""),
            "names":     emp.pop("role_name_list", []),
            "ids":       emp.pop("role_ids", []),
        }

        return emp

    except Exception as e:
        print(f"Error verifying credentials: {e}")
        return None

@router.post("/auth/login")
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    request: Request = None,   # ← keep type as Request; no `| None`
):
    employee = verify_employee_credentials(form_data.username, form_data.password)
    if not employee:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    emp_id = str(employee["id"])
    email = employee.get("email") or employee.get("email_address")

    access_token = create_access_token(
        data={
            "sub": emp_id,
            "email": email,
            "roles": employee.get("roles", {}).get("names", []),
        },
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )

    # best-effort logging
    try:
        client_ip = request.client.host if request else None
        user_agent = request.headers.get("user-agent") if request else None
        log_login(employee_id=emp_id, ip_address=client_ip, user_agent=user_agent)
    except Exception as log_err:
        print(f"login log failed: {log_err}")

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "employee": employee,  # return exactly what your verifier returns
    }


@router.post("/auth/logout")
async def logout(
    request: Request,
    current_employee: dict = Depends(get_current_employee)
):
    """Employee logout endpoint"""
    try:
        # Log the logout action
        client_ip = request.client.host if request else None
        user_agent = request.headers.get("user-agent") if request else None
        
        log_logout(
            employee_id=current_employee["id"],
            ip_address=client_ip,
            user_agent=user_agent
        )
        
        return {
            "message": "Successfully logged out",
            "employee_id": current_employee["id"]
        }
        
    except Exception as e:
        print(f"Logout error: {e}")
        raise HTTPException(status_code=500, detail="Logout failed")

@router.get("/auth/me")
async def get_current_employee_info(current_employee: dict = Depends(get_current_employee)):
    """Get current employee information"""
    try:
        # Fetch current employee details from database
        # SELECT 
        #     e.id, 
        #     e.name, 
        #     e.email_address, 
        #     e.password,
        #     e.designation,
        #     STRING_AGG(r.role_name, ', ') AS roles
        # FROM employees e
        # LEFT JOIN user_roles ur 
        #     ON e.id = ur.user_id
        # LEFT JOIN roles r 
        #     ON ur.role_id = r.role_id
        # WHERE e.email_address = %s
        # GROUP BY e.id, e.name, e.email_address, e.password, e.designation

        query = """
            SELECT 
                e.id, 
                e.name, 
                e.email_address, 
                e.password,
                e.designation,
                STRING_AGG(r.role_name, ', ') AS roles
            FROM employees e
            LEFT JOIN user_roles ur 
                ON e.id = ur.user_id
            LEFT JOIN roles r 
                ON ur.role_id = r.role_id
            WHERE e.email_address = %s
            GROUP BY e.id, e.name, e.email_address, e.password, e.designation
        """
        results = select_query(query, (current_employee["id"],))
        
        if results:
            employee = results[0]
            return {
                "id": employee["id"],
                "name": employee["name"],
                "email": employee["email_address"],
                "role": employee["role"],
                "created_at": employee["created_at"],
                "updated_at": employee["updated_at"]
            }
        else:
            raise HTTPException(status_code=404, detail="Employee not found")
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error getting employee info: {e}")
        raise HTTPException(status_code=500, detail="Failed to get employee information")

@router.post("/auth/refresh")
async def refresh_token(
    request: Request,
    current_employee: dict = Depends(get_current_employee)
):
    """Refresh access token"""
    try:
        print(f"Current employee: {current_employee}")
        # Create new access token
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": current_employee["id"], "email": current_employee["email_address"], "role": current_employee["role"]},
            expires_delta=access_token_expires
        )
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60
        }
        
    except Exception as e:
        print(f"Token refresh error: {e}")
        raise HTTPException(status_code=500, detail="Token refresh failed")

@router.post("/auth/reset-password")
async def reset_password(
    email: str,
    new_password: str,
    current_employee: dict = Depends(get_current_employee)
):
    """Reset employee password (admin only)"""
    try:
        from employees.services import update_employee_password
        
        # Check if current user is admin
        if current_employee.get("role") != "admin":
            raise HTTPException(
                status_code=403,
                detail="Only administrators can reset passwords"
            )
        
        # Validate password strength
        from auth.utils import is_password_strong
        is_strong, issues = is_password_strong(new_password)
        if not is_strong:
            raise HTTPException(
                status_code=400,
                detail=f"Password does not meet security requirements: {', '.join(issues)}"
            )
        
        # Update the password
        success = update_employee_password(email, new_password)
        if not success:
            raise HTTPException(
                status_code=404,
                detail="Employee not found or password update failed"
            )
        
        return {"message": "Password reset successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Password reset error: {e}")
        raise HTTPException(status_code=500, detail="Password reset failed")

@router.post("/auth/change-password")
async def change_password(
    current_password: str,
    new_password: str,
    current_employee: dict = Depends(get_current_employee)
):
    """Change current employee's password"""
    try:
        from employees.services import update_employee_password
        from auth.utils import is_password_strong
        
        # Verify current password
        if not verify_employee_credentials(current_employee["email_address"], current_password):
            raise HTTPException(
                status_code=401,
                detail="Current password is incorrect"
            )
        
        # Validate new password strength
        is_strong, issues = is_password_strong(new_password)
        if not is_strong:
            raise HTTPException(
                status_code=400,
                detail=f"Password does not meet security requirements: {', '.join(issues)}"
            )
        
        # Update the password
        success = update_employee_password(current_employee["id"], new_password)
        if not success:
            raise HTTPException(
                status_code=500,
                detail="Password update failed"
            )
        
        return {"message": "Password changed successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Password change error: {e}")
        raise HTTPException(status_code=500, detail="Password change failed")
