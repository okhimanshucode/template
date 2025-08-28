from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from notifications.services import (
    get_notification_by_id,
    create_notification,
    mark_notification_as_read,
    mark_all_notifications_as_read,
    delete_notification,
    get_unread_notifications,
    get_read_notifications,
    get_notifications_by_type
)
from notifications.schemas import (
    Notification,
    NotificationCreate,
    NotificationUpdate
)

router = APIRouter()


@router.get("/notifications/{notification_id}", response_model=Notification)
def get_notification(notification_id: str):
    """Get notification by ID"""
    notification = get_notification_by_id(notification_id)
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    return notification

@router.post("/notifications", response_model=Notification)
def create_new_notification(notification: NotificationCreate):
    """Create new notification"""
    notification_data = notification.dict()
    new_notification = create_notification(notification_data)
    if not new_notification:
        raise HTTPException(status_code=500, detail="Failed to create notification")
    return new_notification

@router.put("/notifications/{notification_id}", response_model=Notification)
def update_notification_data(notification_id: str, notification: NotificationUpdate):
    """Update notification"""
    updates = notification.dict()
    updated_notification = mark_notification_as_read(notification_id)
    if not updated_notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    return updated_notification

@router.delete("/notifications/{notification_id}")
def delete_notification_data(notification_id: str):
    """Delete notification"""
    success = delete_notification(notification_id)
    if not success:
        raise HTTPException(status_code=404, detail="Notification not found")
    return {"message": "Notification deleted successfully"}

@router.put("/notifications/mark-all-read")
def mark_all_notifications_read_data(user_id: str = Query(..., description="User ID")):
    """Mark all notifications as read for user"""
    success = mark_all_notifications_as_read(user_id)
    return {"message": "All notifications marked as read", "success": success}

@router.get("/notifications/unread", response_model=List[Notification])
def get_unread_notifications_data(user_id: str = Query(..., description="User ID")):
    """Get unread notifications for user"""
    notifications = get_unread_notifications(user_id)
    return notifications

@router.get("/notifications/read", response_model=List[Notification])
def get_read_notifications_data(user_id: str = Query(..., description="User ID")):
    """Get read notifications for user"""
    notifications = get_read_notifications(user_id)
    return notifications

@router.get("/notifications/type/{notification_type}", response_model=List[Notification])
def get_notifications_by_type_data(
    notification_type: str,
    user_id: str = Query(..., description="User ID")
):
    """Get notifications by type for user"""
    notifications = get_notifications_by_type(user_id, notification_type)
    return notifications
