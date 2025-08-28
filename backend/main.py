from dotenv import load_dotenv
from fastapi import FastAPI, Request
load_dotenv()
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import traceback
from employees.routes import router as employee_router
from scheduling.routes import router as scheduling_router
from leave.routes import router as leave_router
from reports.routes import router as reports_router
from notifications.routes import router as notifications_router
from rotations.routes import router as rotations_router
from employee_rotations.routes import router as employee_rotations_router
from audit.routes import router as audit_router
from employee_activities.routes import router as employee_activities_router
from shift_codes.routes import router as shift_codes_router
from absence_types.routes import router as absence_types_router
from payroll_codes.routes import router as payroll_codes_router
from roles.routes import router as roles_router
from auth.routes import router as auth_router
from campaigns.routes import router as campaigns_router
from core.activity_middleware import ActivityLoggingMiddleware
from datetime import datetime

app = FastAPI(
    title="Quantanite WFM Tool - Mock API",
    description="Workforce Management API with mock data endpoints",
    version="1.0.0"
)

# Add CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add activity logging middleware
app.add_middleware(ActivityLoggingMiddleware)

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler for unhandled errors"""
    print(f"Unhandled exception: {exc}")
    print(f"Traceback: {traceback.format_exc()}")
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "message": "An unexpected error occurred. Please try again.",
            "type": "internal_error"
        }
    )

@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail,
            "message": str(exc.detail),
            "type": "http_error"
        }
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors"""
    return JSONResponse(
        status_code=422,
        content={
            "detail": "Validation error",
            "message": "Invalid request data",
            "errors": exc.errors(),
            "type": "validation_error"
        }
    )

# Include all routers
app.include_router(auth_router, prefix="/api/v1", tags=["authentication"])
app.include_router(employee_router, prefix="/api/v1", tags=["employees"])
app.include_router(scheduling_router, prefix="/api/v1", tags=["scheduling"])
app.include_router(leave_router, prefix="/api/v1", tags=["leave"])
app.include_router(reports_router, prefix="/api/v1", tags=["reports"])
app.include_router(notifications_router, prefix="/api/v1", tags=["notifications"])
app.include_router(rotations_router, prefix="/api/v1", tags=["rotations"])
app.include_router(employee_rotations_router, prefix="/api/v1", tags=["employee-rotations"])
app.include_router(audit_router, prefix="/api/v1", tags=["audit-trail"])
app.include_router(employee_activities_router, prefix="/api/v1", tags=["employee-activities"])
app.include_router(shift_codes_router, prefix="/api/v1", tags=["shift-codes"])
app.include_router(absence_types_router, prefix="/api/v1", tags=["absence-types"])
app.include_router(payroll_codes_router, prefix="/api/v1", tags=["payroll-codes"])
app.include_router(roles_router, tags=["roles"])
app.include_router(campaigns_router, prefix="/api/v1", tags=["campaigns"])

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Quantanite WFM API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "endpoints": {
            "authentication": "/api/v1/auth",
            "employees": "/api/v1/employees",
            "scheduling": "/api/v1/schedules",
            "leave": "/api/v1/holiday-requests",
            "reports": "/api/v1/analytics",
            "notifications": "/api/v1/notifications",
            "rotations": "/api/v1/rotations",
            "employee-rotations": "/api/v1/employee-rotations",
            "audit-trail": "/api/v1/audit-trail",
            "employee-activities": "/api/v1/employee-activities",
            "shift-codes": "/api/v1/shift-codes",
            "absence-types": "/api/v1/absence-types",
            "payroll-codes": "/api/v1/payroll-codes",
            "roles": "/api/v1/roles",
            "campaigns": "/api/v1/campaigns"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/api/v1")
async def api_info():
    """API v1 information endpoint"""
    return {
        "message": "Quantanite WFM API v1",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "authentication": "/api/v1/auth",
            "employees": "/api/v1/employees",
            "scheduling": "/api/v1/schedules",
            "leave": "/api/v1/holiday-requests",
            "reports": "/api/v1/analytics",
            "notifications": "/api/v1/notifications",
            "rotations": "/api/v1/rotations",
            "employee-rotations": "/api/v1/employee-rotations",
            "audit-trail": "/api/v1/audit-trail",
            "employee-activities": "/api/v1/employee-activities",
            "shift-codes": "/api/v1/shift-codes",
            "absence-types": "/api/v1/absence-types",
            "payroll-codes": "/api/v1/payroll-codes",
            "roles": "/api/v1/roles",
            "campaigns": "/api/v1/campaigns"
        }
    }
