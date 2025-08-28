from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from enum import Enum

class NotificationType(str, Enum):
    SCHEDULE_CHANGE = "schedule_change"
    SHIFT_REMINDER = "shift_reminder"
    HOLIDAY_UPDATE = "holiday_update"
    SHIFT_SWAP = "shift_swap"
    GENERAL = "general"

class Notification(BaseModel):
    id: str
    user_id: str
    type: NotificationType
    title: str
    message: str
    read: bool
    created_at: datetime

class NotificationCreate(BaseModel):
    user_id: str
    type: NotificationType
    title: str
    message: str

class NotificationUpdate(BaseModel):
    read: bool
