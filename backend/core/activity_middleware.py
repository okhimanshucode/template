from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import StreamingResponse
import json
import time
import re
from typing import Optional
from audit.services import log_audit_trail

class ActivityLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware to automatically log user activities for ALL modules"""
    
    def __init__(self, app, exclude_paths: list = None):
        super().__init__(app)
        self.exclude_paths = exclude_paths or [
            "/docs",
            "/redoc",
            "/openapi.json",
            "/health",
            "/favicon.ico",
            "/",
            "/api/v1"
        ]
    
    async def dispatch(self, request: Request, call_next):
        # Skip logging for excluded paths
        if any(request.url.path.startswith(path) for path in self.exclude_paths):
            return await call_next(request)
        
        # Get client IP and user agent
        client_ip = self._get_client_ip(request)
        user_agent = request.headers.get("user-agent", "")
        
        # Get employee ID from request
        employee_id = self._get_employee_id(request)
        
        # Determine action type and entity type based on request
        action_type, entity_type, entity_id = self._determine_activity_info(request)
        
        # Store original request body for logging
        original_body = None
        if request.method in ["POST", "PUT", "PATCH"]:
            try:
                original_body = await request.body()
                # Recreate the request body for downstream processing
                request._body = original_body
            except Exception:
                pass
        
        # Process the request
        start_time = time.time()
        response = await call_next(request)
        duration = time.time() - start_time
        
        # Log the activity if we have an employee ID and valid entity type
        if employee_id and entity_type != "unknown":
            try:
                # Get request data for logging
                request_data = None
                if original_body and request.method in ["POST", "PUT", "PATCH"]:
                    try:
                        request_data = json.loads(original_body.decode())
                    except:
                        request_data = original_body.decode()
                
                # Log the activity
                log_audit_trail(
                    employee_id=employee_id,
                    action_type=action_type,
                    entity_type=entity_type,
                    entity_id=entity_id,
                    new_value=request_data,
                    ip_address=client_ip,
                    user_agent=user_agent
                )
            except Exception as e:
                print(f"Error logging activity in middleware: {e}")
        
        return response
    
    def _get_client_ip(self, request: Request) -> str:
        """Extract client IP address from request"""
        # Check for forwarded headers first
        forwarded_for = request.headers.get("x-forwarded-for")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        # Check for real IP header
        real_ip = request.headers.get("x-real-ip")
        if real_ip:
            return real_ip
        
        # Fall back to client host
        return request.client.host if request.client else "unknown"
    
    def _get_employee_id(self, request: Request) -> Optional[str]:
        """Extract employee ID from request"""
        auth_header = request.headers.get("authorization")
        if auth_header and auth_header.startswith("Bearer "):
            return "system_employee"  # Replace with actual employee ID extraction
        
        employee_id = request.headers.get("x-employee-id")
        if employee_id:
            return employee_id
        
        user_id = request.headers.get("x-user-id") # Backward compatibility
        if user_id:
            return user_id
        
        return None
    
    def _determine_activity_info(self, request: Request) -> tuple[str, str, Optional[str]]:
        """Determine action type, entity type, and entity ID from request for ALL modules"""
        # Determine action type from HTTP method
        action_type = {
            "GET": "READ",
            "POST": "CREATE",
            "PUT": "UPDATE",
            "PATCH": "UPDATE",
            "DELETE": "DELETE"
        }.get(request.method, "READ")
        
        # Parse URL path to extract entity information
        path = request.url.path.strip("/")
        path_parts = path.split("/")
        
        entity_type = "unknown"
        entity_id = None
        
        # Handle different URL patterns
        if len(path_parts) >= 3 and path_parts[0] == "api" and path_parts[1] == "v1":
            # Pattern: /api/v1/{entity_type}/{entity_id?}
            entity_type = path_parts[2]
            
            # Extract entity ID if present (UUID or numeric)
            if len(path_parts) >= 4:
                potential_id = path_parts[3]
                # Check if it's a UUID or numeric ID
                if self._is_valid_entity_id(potential_id):
                    entity_id = potential_id
                # Check for additional path segments that might be entity IDs
                elif len(path_parts) >= 5 and self._is_valid_entity_id(path_parts[4]):
                    entity_id = path_parts[4]
        
        # Handle special cases for login/logout
        if "login" in path.lower():
            action_type = "LOGIN"
            entity_type = "auth"
        elif "logout" in path.lower():
            action_type = "LOGOUT"
            entity_type = "auth"
        
        # Handle summary endpoints (don't log as separate entities)
        if any(keyword in path.lower() for keyword in ["summary", "recent", "system"]):
            entity_type = f"{entity_type}_summary"
        
        return action_type, entity_type, entity_id
    
    def _is_valid_entity_id(self, potential_id: str) -> bool:
        """Check if a string is a valid entity ID (UUID or numeric)"""
        if not potential_id:
            return False
        
        # UUID pattern
        uuid_pattern = re.compile(r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$', re.IGNORECASE)
        if uuid_pattern.match(potential_id):
            return True
        
        # Numeric ID pattern
        if potential_id.isdigit():
            return True
        
        # Alphanumeric ID pattern (for backward compatibility)
        if potential_id.replace("-", "").replace("_", "").isalnum():
            return True
        
        return False 