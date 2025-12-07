from sqlalchemy.orm import Session
from app.models import Meeting
from app.schemas import MeetingCreate
from datetime import datetime
from typing import List, Optional

def create_meeting(db: Session, meeting: MeetingCreate) -> Meeting:
    db_meeting = Meeting(
        subject=meeting.subject,
        date=meeting.date,
        time=meeting.time,
        status="processing"
    )
    db.add(db_meeting)
    db.commit()
    db.refresh(db_meeting)
    return db_meeting

def get_meeting(db: Session, meeting_id: str) -> Optional[Meeting]:
    return db.query(Meeting).filter(Meeting.id == meeting_id).first()

def get_all_meetings(db: Session) -> List[Meeting]:
    return db.query(Meeting).order_by(Meeting.created_at.desc()).all()

def update_meeting(
    db: Session,
    meeting_id: str,
    transcript: str = None,
    discussed_points: List[str] = None,
    action_items: List[dict] = None,
    status: str = None
) -> Optional[Meeting]:
    meeting = get_meeting(db, meeting_id)
    if not meeting:
        return None
    
    if transcript is not None:
        meeting.transcript = transcript
    if discussed_points is not None:
        meeting.discussed_points = discussed_points
    if action_items is not None:
        meeting.action_items = action_items
    if status is not None:
        meeting.status = status
    
    meeting.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(meeting)
    return meeting

