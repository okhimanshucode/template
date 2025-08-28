from fastapi import APIRouter, HTTPException, Query, Depends
from typing import List, Optional
from uuid import UUID
from auth.dependencies import get_current_employee
from .services import (
    fetch_employee_by_email,
    get_all_employees,
    get_employee_by_id,
    create_employee,
    create_employees_bulk,
    update_employee,
    delete_employee,
    get_employee_availability,
    update_employee_availability,
    get_employee_preferences,
    update_employee_preferences,
    # New password management functions
    initiate_forgot_password,
    verify_otp_and_reset_password,
    change_password,
    verify_otp,
    check_password_strength,
    generate_initial_password_for_employee
)
from .schemas import (
    EmployeeCreate,
    EmployeeUpdate,
    EmployeeAvailability,
    EmployeePreferences,
    EmployeeResponse,
    EmployeesResponse,
    EmployeeAvailabilityResponse,
    EmployeePreferencesResponse,
    EmployeeCreateBulk,
    EmployeeDeleteResponse,
    # New password management schemas
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    ResetPasswordRequest,
    ResetPasswordResponse,
    ChangePasswordRequest,
    ChangePasswordResponse,
    OTPVerificationRequest,
    OTPVerificationResponse,
    PasswordStrengthResponse
)

router = APIRouter()

@router.get("/get-users-by-email/{email}", response_model=EmployeeResponse)
def get_user(email: str):
    """Fetch user from database"""
    try:
        user = fetch_employee_by_email(email)
        if user:
            return {
        "status": "Success",
        "code": 200,
        "data": [user]
    } 
        raise HTTPException(status_code=404, message="User not found")
    except Exception as e:
        raise HTTPException(status_code=500, message=f"Database error: {str(e)}")

# Employee management endpoints
@router.get("/get-all-employees", response_model=EmployeesResponse)
def get_employees():
    """Get all employees"""
    employees = get_all_employees()
    return {
        "status": "Success",
        "code": 200,
        "data": employees
    }  

@router.get("/get-employee-by-id/{employee_id}", response_model=EmployeeResponse)
def get_employee(employee_id: str):
    """Get employee by ID"""
    print(employee_id)
    employee = get_employee_by_id(employee_id)
    if not employee:
        raise HTTPException(status_code=404, message="Employee not found", status="error")
    return {
        "status": "Success",
        "code": 200,
        "data": [employee]
    }  

@router.post("/create-new-employees", response_model=EmployeeResponse)
def create_new_employee(employee: EmployeeCreate, current_employee: dict = Depends(get_current_employee)):
    employee_data = employee.dict()
    new_employee = create_employee(employee_data, logged_by_employee_id=current_employee["id"])
    if not new_employee:
        raise HTTPException(status_code=500, detail="Failed to create employee")
    # TODO: send email to user for password setup
    return {"status": "Success", "code": 200, "data": [new_employee]}

@router.post("/create-new-employees-bulk", response_model=EmployeeResponse)
def create_new_employees_bulk(bulk_data: EmployeeCreateBulk, current_employee: dict = Depends(get_current_employee)):
    """Create new employees in bulk"""
    employees_to_create = [emp.dict() for emp in bulk_data.employees]
    result = create_employees_bulk(employees_to_create, logged_by_employee_id=current_employee["id"])
    
    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])
            
    return {
        "status": "Success",
        "code": 200,
        "data": result["employees"]
    }

@router.put("/update-employees/{employee_id}", response_model=EmployeeResponse)
def update_employee_data(employee_id: str, employee: EmployeeUpdate, current_employee: dict = Depends(get_current_employee)):
    """Update employee"""
    updates = employee.dict(exclude_unset=True)
    updated_employee = update_employee(employee_id, updates, logged_by_employee_id=current_employee["id"])
    if not updated_employee:
        raise HTTPException(status_code=404, message="Employee not found", status="error")
    return {
        "status": "Success",
        "code": 200,
        "data": [updated_employee]
    }   

@router.delete("/delete-employees/{employee_id}", response_model=EmployeeDeleteResponse)
def delete_employee_data(employee_id: str, current_employee: dict = Depends(get_current_employee)):
    """Delete employee"""
    try:
        print(f"Attempting to delete employee with ID: {employee_id}")
        
        # First check if employee exists
        from .services import get_employee_by_id
        existing_employee = get_employee_by_id(employee_id)
        if not existing_employee:
            print(f"Employee with ID {employee_id} not found in database")
            raise HTTPException(status_code=404, detail="Employee not found")
        
        print(f"Employee found: {existing_employee.get('name', 'Unknown')}")
        
        success = delete_employee(employee_id, logged_by_employee_id=current_employee["id"])
        if not success:
            raise HTTPException(status_code=500, detail="Employee could not be deleted")
        
        print(f"Employee {employee_id} deleted successfully")
        return {
            "status": "Success",
            "code": 200,
            "message": "Employee deleted successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in delete endpoint: {e}")
        raise HTTPException(status_code=500, detail="Internal server error during deletion")

@router.get("/get-employee-availability/{employee_id}", response_model=EmployeeAvailabilityResponse)
def get_employee_availability_data(employee_id: str):
    """Get employee availability"""
    availability = get_employee_availability(employee_id)
    return {
        "status": "Success",
        "code": 200,
        "data": availability
    }

@router.put("/update-employee-availability/{employee_id}", response_model=EmployeeAvailabilityResponse)
def update_employee_availability_data(employee_id: UUID, availability: EmployeeAvailability, current_employee: dict = Depends(get_current_employee)):
    """Update employee availability"""
    availability_data = availability.dict()
    updated_availability = update_employee_availability(availability_data, employee_id, logged_by_employee_id=current_employee["id"])
    if not updated_availability:
        raise HTTPException(status_code=500, detail="Failed to update availability")
    return {
        "status": "Success",
        "code": 200,
        "data": [updated_availability]
    }

@router.get("/get-employee-preference/{employee_id}", response_model=EmployeePreferencesResponse)
def get_employee_preferences_data(employee_id: UUID):
    """Get employee preferences"""
    preferences = get_employee_preferences(employee_id)
    if not preferences:
        raise HTTPException(status_code=404, detail="Employee preferences not found")
    return {
        "status": "Success",
        "code": 200,
        "data": [preferences]
    }

@router.put("/update-employee-preferences/{employee_id}", response_model=EmployeePreferencesResponse)
def update_employee_preferences_data(employee_id: UUID, preferences: EmployeePreferences, current_employee: dict = Depends(get_current_employee)):
    """Update employee preferences"""
    preferences_data = preferences.dict()
    updated_preferences = update_employee_preferences(preferences_data, employee_id, logged_by_employee_id=current_employee["id"])
    if not updated_preferences:
        raise HTTPException(status_code=500, detail="Failed to update preferences")
    return {
        "status": "Success",
        "code": 200,
        "data": [updated_preferences]
    }

@router.get("/get-employees-by-role/{role_name}", response_model=EmployeesResponse)
def get_employees_by_role(role_name: str):
    """Get employees by role name"""
    from .services import get_employees_by_role
    employees = get_employees_by_role(role_name)
    return {
        "status": "Success",
        "code": 200,
        "data": employees
    }

@router.get("/get-all-roles")
def get_all_roles():
    """Get all available roles"""
    from .services import get_all_roles
    roles = get_all_roles()
    return {
        "status": "Success",
        "code": 200,
        "data": roles
    }

@router.get("/test-agent-role")
def test_agent_role():
    """Test endpoint to verify Agent role ID"""
    from .services import get_agent_role_id, get_all_roles
    agent_role_id = get_agent_role_id()
    all_roles = get_all_roles()
    return {
        "status": "Success",
        "code": 200,
        "data": {
            "agent_role_id": agent_role_id,
            "all_roles": all_roles
        }
    }

# Password Management Routes
@router.post("/forgot-password", response_model=ForgotPasswordResponse)
def forgot_password(request: ForgotPasswordRequest):
    """
    Initiate forgot password process by sending OTP to email
    """
    try:
        result = initiate_forgot_password(request.email_address)
        print(f"Result: {result}")
        return result
    except Exception as e:
        print(f"Error in forgot password endpoint: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/reset-password", response_model=ResetPasswordResponse)
def reset_password(request: ResetPasswordRequest):
    """
    Reset password using OTP
    """
    try:
        result = verify_otp_and_reset_password(
            request.email_address, 
            request.otp, 
            request.new_password
        )
        return result
    except Exception as e:
        print(f"Error in reset password endpoint: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/change-password", response_model=ChangePasswordResponse)
def change_password_route(request: ChangePasswordRequest, current_employee: dict = Depends(get_current_employee)):
    """
    Change password for authenticated user
    """
    try:
        # Validate password confirmation
        if request.new_password != request.confirm_password:
            raise HTTPException(status_code=400, detail="New password and confirmation password do not match")
        
        result = change_password(
            current_employee["id"], 
            request.current_password, 
            request.new_password
        )
        return result
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in change password endpoint: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/verify-otp", response_model=OTPVerificationResponse)
def verify_otp_route(request: OTPVerificationRequest):
    """
    Verify OTP without resetting password
    """
    try:
        result = verify_otp(request.email_address, request.otp)
        return result
    except Exception as e:
        print(f"Error in verify OTP endpoint: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/check-password-strength", response_model=PasswordStrengthResponse)
def check_password_strength_route(password: str):
    """
    Check password strength and provide suggestions
    """
    try:
        result = check_password_strength(password)
        return result
    except Exception as e:
        print(f"Error in check password strength endpoint: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/generate-initial-password/{email_address}")
def generate_initial_password_route(email_address: str, current_employee: dict = Depends(get_current_employee)):
    """
    Generate initial password for employee and send via email
    """
    try:
        result = generate_initial_password_for_employee(email_address)
        return result
    except Exception as e:
        print(f"Error in generate initial password endpoint: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
