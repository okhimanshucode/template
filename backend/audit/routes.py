from fastapi import APIRouter, HTTPException, Query, Depends
from typing import List, Optional
from datetime import datetime, timedelta
from audit.services import (
    get_audit_trail,
    get_audit_trail_by_id,
    get_employee_audit_summary,
    get_system_audit_summary,
    log_audit_trail,
    get_last_action_for_entity,
    get_entity_change_history,
    get_audit_trail_with_employee_details
)
from audit.schemas import (
    AuditTrailResponse,
    AuditTrailFilter,
    AuditTrailSummary,
    ActionType
)

router = APIRouter()

@router.get("/audit-trail", response_model=List[AuditTrailResponse])
async def get_audit_logs(
    employee_id: Optional[str] = Query(None, description="Filter by employee ID"),
    action_type: Optional[ActionType] = Query(None, description="Filter by action type"),
    entity_type: Optional[str] = Query(None, description="Filter by entity type (any module)"),
    entity_id: Optional[str] = Query(None, description="Filter by entity ID"),
    start_date: Optional[datetime] = Query(None, description="Filter by start date"),
    end_date: Optional[datetime] = Query(None, description="Filter by end date"),
    limit: int = Query(100, ge=1, le=1000, description="Number of records to return"),
    offset: int = Query(0, ge=0, description="Number of records to skip")
):
    """Get audit trail with optional filtering for ALL modules"""
    try:
        filters = {
            'employee_id': employee_id,
            'action_type': action_type.value if action_type else None,
            'entity_type': entity_type,
            'entity_id': entity_id,
            'start_date': start_date,
            'end_date': end_date,
            'limit': limit,
            'offset': offset
        }
        
        # Remove None values
        filters = {k: v for k, v in filters.items() if v is not None}
        
        logs = get_audit_trail(filters)
        return logs
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching audit trail: {str(e)}")

# Move this route to the end after all specific routes
# @router.get("/audit-trail/{log_id}", response_model=AuditTrailResponse)
# async def get_audit_log(log_id: str):
#     """Get specific audit trail entry"""
#     try:
#         log_entry = get_audit_trail_by_id(log_id)
#         if not log_entry:
#             raise HTTPException(status_code=404, detail="Audit trail entry not found")
#         return log_entry
#     except HTTPException:
#         raise
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Error fetching audit trail entry: {str(e)}")

@router.get("/audit-trail/entity/{entity_type}/{entity_id}/last-action")
async def get_entity_last_action(entity_type: str, entity_id: str):
    """Get the last action performed on a specific entity (e.g., last modified by username)"""
    try:
        last_action = get_last_action_for_entity(entity_type, entity_id)
        if not last_action:
            raise HTTPException(status_code=200, detail=f"No audit trail found for {entity_type} with ID {entity_id}")
        return last_action
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching last action for entity: {str(e)}")

@router.get("/audit-trail/entity/{entity_type}/{entity_id}/history")
async def get_entity_change_history(
    entity_type: str, 
    entity_id: str,
    limit: int = Query(10, ge=1, le=100, description="Number of history entries to return")
):
    """Get change history for a specific entity (e.g., all modifications, who made them, when)"""
    try:
        history = get_entity_change_history(entity_type, entity_id, limit)
        return {
            "entity_type": entity_type,
            "entity_id": entity_id,
            "history": history,
            "total_entries": len(history)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching entity change history: {str(e)}")

@router.get("/audit-trail/employee/{employee_id}/summary", response_model=AuditTrailSummary)
async def get_employee_audit_summary(
    employee_id: str,
    days: int = Query(30, ge=1, le=365, description="Number of days to look back")
):
    """Get audit summary for a specific employee across ALL modules"""
    try:
        summary = get_employee_audit_summary(employee_id, days)
        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching employee audit summary: {str(e)}")

@router.get("/audit-trail/system/summary", response_model=AuditTrailSummary)
async def get_system_audit_summary(
    days: int = Query(30, ge=1, le=365, description="Number of days to look back")
):
    """Get system-wide audit summary across ALL modules"""
    try:
        summary = get_system_audit_summary(days)
        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching system audit summary: {str(e)}")

@router.get("/audit-trail/recent")
async def get_recent_audit_logs(
    limit: int = Query(20, ge=1, le=100, description="Number of recent entries to return")
):
    """Get recent audit trail entries from ALL modules"""
    try:
        filters = {'limit': limit}
        logs = get_audit_trail_with_employee_details(filters)
        return logs
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching recent audit trail: {str(e)}")

@router.get("/audit-trail/module/{entity_type}")
async def get_audit_logs_by_module(
    entity_type: str,
    employee_id: Optional[str] = Query(None, description="Filter by employee ID"),
    action_type: Optional[ActionType] = Query(None, description="Filter by action type"),
    limit: int = Query(100, ge=1, le=1000, description="Number of records to return"),
    offset: int = Query(0, ge=0, description="Number of records to skip")
):
    """Get audit trail entries for a specific module/entity type"""
    try:
        filters = {
            'entity_type': entity_type,
            'employee_id': employee_id,
            'action_type': action_type.value if action_type else None,
            'limit': limit,
            'offset': offset
        }
        
        # Remove None values
        filters = {k: v for k, v in filters.items() if v is not None}
        
        logs = get_audit_trail_with_employee_details(filters)
        return logs
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching audit trail for module {entity_type}: {str(e)}")

@router.post("/audit-trail/log")
async def create_audit_log(
    employee_id: str,
    action_type: ActionType,
    entity_type: str,  # Allow any entity type
    entity_id: Optional[str] = None,
    old_value: Optional[dict] = None,
    new_value: Optional[dict] = None,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None
):
    """Manually create an audit trail entry for any module (for testing/debugging)"""
    try:
        success = log_audit_trail(
            employee_id=employee_id,
            action_type=action_type.value,
            entity_type=entity_type,
            entity_id=entity_id,
            old_value=old_value,
            new_value=new_value,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        if success:
            return {"message": "Audit trail logged successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to log audit trail")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error logging audit trail: {str(e)}")

# Generic route for getting audit trail by ID - must be at the end after all specific routes
@router.get("/audit-trail/{log_id}", response_model=AuditTrailResponse)
async def get_audit_log(log_id: str):
    """Get specific audit trail entry"""
    try:
        log_entry = get_audit_trail_by_id(log_id)
        if not log_entry:
            raise HTTPException(status_code=404, detail="Audit trail entry not found")
        return log_entry
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching audit trail entry: {str(e)}")
