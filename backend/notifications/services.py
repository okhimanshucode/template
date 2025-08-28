import uuid
from typing import List, Optional, Dict, Any
from datetime import datetime
from core.sql_connection import select_query, insert_query, update_query, delete_query

def get_notifications_by_user(user_id: str) -> List[Dict[str, Any]]:
    """Get notifications for a specific user"""
    try:
        sql = "SELECT * FROM notifications WHERE user_id = %s ORDER BY created_at DESC"
        results = select_query(sql, (user_id,))
        return results
    except Exception as e:
        print(f"Error fetching notifications: {e}")
        return []

def get_notification_by_id(notification_id: str) -> Optional[Dict[str, Any]]:
    """Get specific notification by ID"""
    try:
        sql = "SELECT * FROM notifications WHERE id = %s"
        results = select_query(sql, (notification_id,))
        return results[0] if results else None
    except Exception as e:
        print(f"Error fetching notification: {e}")
        return None

def create_notification(notification_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Create new notification"""
    try:
        notification_id = str(uuid.uuid4())
        sql = """
            INSERT INTO notifications (id, user_id, title, message, type, priority, is_read)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING *
        """
        values = (
            notification_id,
            notification_data.get('user_id'),
            notification_data.get('title'),
            notification_data.get('message'),
            notification_data.get('type', 'info'),
            notification_data.get('priority', 'medium'),
            notification_data.get('is_read', False)
        )
        
        results = insert_query(sql, values)
        if results:
            return get_notification_by_id(notification_id)
        return None
    except Exception as e:
        print(f"Error creating notification: {e}")
        return None

def mark_notification_as_read(notification_id: str) -> bool:
    """Mark notification as read"""
    try:
        sql = "UPDATE notifications SET is_read = true, updated_at = NOW() WHERE id = %s"
        result = update_query(sql, (notification_id,))
        return result
    except Exception as e:
        print(f"Error marking notification as read: {e}")
        return False

def mark_all_notifications_as_read(user_id: str) -> bool:
    """Mark all notifications as read for a user"""
    try:
        sql = "UPDATE notifications SET is_read = true, updated_at = NOW() WHERE user_id = %s"
        result = update_query(sql, (user_id,))
        return result
    except Exception as e:
        print(f"Error marking all notifications as read: {e}")
        return False

def delete_notification(notification_id: str) -> bool:
    """Delete notification"""
    try:
        sql = "DELETE FROM notifications WHERE id = %s"
        result = delete_query(sql, (notification_id,))
        return result
    except Exception as e:
        print(f"Error deleting notification: {e}")
        return False

def get_unread_notifications(user_id: str) -> List[Dict[str, Any]]:
    """Get unread notifications for a user"""
    try:
        sql = "SELECT * FROM notifications WHERE user_id = %s AND is_read = false ORDER BY created_at DESC"
        results = select_query(sql, (user_id,))
        return results
    except Exception as e:
        print(f"Error fetching unread notifications: {e}")
        return []

def get_read_notifications(user_id: str) -> List[Dict[str, Any]]:
    """Get read notifications for a user"""
    try:
        sql = "SELECT * FROM notifications WHERE user_id = %s AND is_read = true ORDER BY created_at DESC"
        results = select_query(sql, (user_id,))
        return results
    except Exception as e:
        print(f"Error fetching read notifications: {e}")
        return []

def get_notifications_by_type(user_id: str, notification_type: str) -> List[Dict[str, Any]]:
    """Get notifications by type for a user"""
    try:
        sql = "SELECT * FROM notifications WHERE user_id = %s AND type = %s ORDER BY created_at DESC"
        results = select_query(sql, (user_id, notification_type))
        return results
    except Exception as e:
        print(f"Error fetching notifications by type: {e}")
        return []
