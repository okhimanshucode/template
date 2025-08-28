from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from datetime import datetime
from core.sql_connection import select_query

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

SECRET_KEY = "YOUR_SECRET_KEY_CHANGE_IN_PRODUCTION"
ALGORITHM = "HS256"

async def get_current_employee(token: str = Depends(oauth2_scheme)):
    """Get current authenticated employee from JWT token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        employee_id: str = payload.get("sub")
        email: str = payload.get("email")
        role: str = payload.get("role")
        
        if employee_id is None or email is None:
            raise credentials_exception
            
        # Verify employee still exists in database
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
        results = select_query(query, (email,))
        
        if not results:
            raise credentials_exception
            
        employee = results[0]
        return {
            "id": employee["id"],
            "name": employee["name"],
            "email": employee["email_address"],
            "role": employee["roles"],
        }
        
    except JWTError:
        raise credentials_exception
    except Exception as e:
        print(f"Error validating token: {e}")
        raise credentials_exception

def require_role(required_roles: list[str]):
    """Dependency to require specific employee roles"""
    async def checker(current_employee: dict = Depends(get_current_employee)):
        if current_employee["role"] not in required_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        return current_employee
    return checker

def require_employee_id(employee_id: str):
    """Dependency to require specific employee ID or admin role"""
    async def checker(current_employee: dict = Depends(get_current_employee)):
        if current_employee["id"] != employee_id and current_employee["role"] not in ["admin", "manager"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied to this resource"
            )
        return current_employee
    return checker

# Role-based access control
require_admin = require_role(["admin"])
require_manager = require_role(["admin", "manager"])
require_employee = require_role(["admin", "manager", "employee"])
