from pydantic import BaseModel
from datetime import date, time, datetime
from typing import List, Optional

class ActionItem(BaseModel):
    description: str
    owner: str
    dueDate: str

class MeetingBase(BaseModel):
    subject: str
    date: date
    time: time

class MeetingCreate(MeetingBase):
    pass

class MeetingResponse(MeetingBase):
    id: str
    status: str
    discussedPoints: Optional[List[str]] = None
    actionItems: Optional[List[ActionItem]] = None
    transcript: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class MeetingListResponse(BaseModel):
    id: str
    subject: str
    date: date
    time: time
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

