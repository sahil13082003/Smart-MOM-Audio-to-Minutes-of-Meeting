from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime, date, time
import tempfile
import os

from app.database import get_db, SessionLocal
from app.models import Meeting
from app.schemas import MeetingResponse, MeetingListResponse, ActionItem
from app.services import audio_service, mom_generation_service, meeting_repository
from app.services.pdf_service import generate_pdf
from app.services.docx_service import generate_docx

router = APIRouter()

@router.post("/meetings", response_model=MeetingResponse)
async def create_meeting(
    background_tasks: BackgroundTasks,
    audio: UploadFile = File(...),
    subject: str = Form(...),
    date: Optional[str] = Form(None),
    time_str: Optional[str] = Form(None, alias="time"),
    db: Session = Depends(get_db)
):
    """Create a new meeting and process audio"""
    from app.schemas import MeetingCreate
    from datetime import time as time_class
    
    # Parse date and time
    if date:
        meeting_date = datetime.fromisoformat(date).date()
    else:
        meeting_date = datetime.now().date()
    
    if time_str:
        time_parts = time_str.split(":")
        meeting_time = time_class(int(time_parts[0]), int(time_parts[1]))
    else:
        now = datetime.now()
        meeting_time = now.time()
    
    # Create meeting record
    meeting_data = MeetingCreate(
        subject=subject,
        date=meeting_date,
        time=meeting_time
    )
    db_meeting = meeting_repository.create_meeting(db, meeting_data)
    
    # Read audio file content before closing
    audio_content = await audio.read()
    
    # Process audio asynchronously in background
    background_tasks.add_task(
        process_meeting_audio,
        db_meeting.id,
        audio_content,
        subject,
        meeting_date.isoformat(),
        meeting_time.strftime("%H:%M")
    )
    
    return MeetingResponse(
        id=db_meeting.id,
        subject=db_meeting.subject,
        date=db_meeting.date,
        time=db_meeting.time,
        status=db_meeting.status,
        discussedPoints=db_meeting.discussed_points,
        actionItems=[ActionItem(**item) for item in (db_meeting.action_items or [])],
        transcript=db_meeting.transcript,
        created_at=db_meeting.created_at,
        updated_at=db_meeting.updated_at
    )

async def process_meeting_audio(meeting_id: str, audio_content: bytes, subject: str, date: str, time: str):
    """Background task to process audio and generate MOM"""
    db = SessionLocal()
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp_file:
            tmp_file.write(audio_content)
            tmp_file_path = tmp_file.name
        
        try:
            # Process audio
            transcript = await audio_service.process_audio_chunks(tmp_file_path)
            
            # Update meeting with transcript
            meeting_repository.update_meeting(db, meeting_id, transcript=transcript)
            
            # Generate MOM
            mom_data = await mom_generation_service.generate_mom_from_transcript(
                transcript, subject, date, time
            )
            
            # Update meeting with MOM data
            meeting_repository.update_meeting(
                db,
                meeting_id,
                discussed_points=mom_data["discussedPoints"],
                action_items=mom_data["actionItems"],
                status="completed"
            )
        finally:
            # Clean up temp file
            if os.path.exists(tmp_file_path):
                os.unlink(tmp_file_path)
    except Exception as e:
        # Update status to failed
        try:
            meeting_repository.update_meeting(db, meeting_id, status="failed")
        except:
            pass
        print(f"Error processing meeting {meeting_id}: {str(e)}")
    finally:
        db.close()

@router.post("/meetings/live", response_model=MeetingResponse)
def create_live_meeting(
    subject: str = Form(...),
    date: Optional[str] = Form(None),
    time_str: Optional[str] = Form(None, alias="time"),
    db: Session = Depends(get_db)
):
    """Create a new live meeting session"""
    from app.schemas import MeetingCreate
    from datetime import time as time_class
    
    # Parse date and time
    if date:
        meeting_date = datetime.fromisoformat(date).date()
    else:
        meeting_date = datetime.now().date()
    
    if time_str:
        time_parts = time_str.split(":")
        meeting_time = time_class(int(time_parts[0]), int(time_parts[1]))
    else:
        now = datetime.now()
        meeting_time = now.time()
    
    # Create meeting record with status="live"
    meeting_data = MeetingCreate(
        subject=subject,
        date=meeting_date,
        time=meeting_time
    )
    db_meeting = meeting_repository.create_meeting(db, meeting_data)
    meeting_repository.update_meeting(db, db_meeting.id, status="live")
    
    return MeetingResponse(
        id=db_meeting.id,
        subject=db_meeting.subject,
        date=db_meeting.date,
        time=db_meeting.time,
        status="live",
        discussedPoints=None,
        actionItems=None,
        transcript=None,
        created_at=db_meeting.created_at,
        updated_at=db_meeting.updated_at
    )

@router.post("/meetings/{meeting_id}/end")
def end_live_meeting(meeting_id: str, db: Session = Depends(get_db)):
    """End a live meeting (triggers final MOM generation)"""
    meeting = meeting_repository.get_meeting(db, meeting_id)
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    # Allow ending if status is live, processing, or completed
    if meeting.status not in ["live", "processing", "completed"]:
        raise HTTPException(status_code=400, detail=f"Cannot end meeting with status: {meeting.status}")
    
    # Status will be updated by WebSocket handler when it processes the end_meeting message
    return {"message": "Meeting end requested", "meeting_id": meeting_id}

@router.get("/meetings", response_model=list[MeetingListResponse])
def get_meetings(db: Session = Depends(get_db)):
    """Get all meetings"""
    meetings = meeting_repository.get_all_meetings(db)
    return [
        MeetingListResponse(
            id=m.id,
            subject=m.subject,
            date=m.date,
            time=m.time,
            status=m.status,
            created_at=m.created_at,
            updated_at=m.updated_at
        )
        for m in meetings
    ]

@router.get("/meetings/{meeting_id}", response_model=MeetingResponse)
def get_meeting(meeting_id: str, db: Session = Depends(get_db)):
    """Get a specific meeting"""
    meeting = meeting_repository.get_meeting(db, meeting_id)
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    return MeetingResponse(
        id=meeting.id,
        subject=meeting.subject,
        date=meeting.date,
        time=meeting.time,
        status=meeting.status,
        discussedPoints=meeting.discussed_points,
        actionItems=[ActionItem(**item) for item in (meeting.action_items or [])],
        transcript=meeting.transcript,
        created_at=meeting.created_at,
        updated_at=meeting.updated_at
    )

@router.get("/meetings/{meeting_id}/download/pdf")
def download_pdf(meeting_id: str, db: Session = Depends(get_db)):
    """Download meeting as PDF"""
    meeting = meeting_repository.get_meeting(db, meeting_id)
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    if meeting.status != "completed":
        raise HTTPException(status_code=400, detail="Meeting not yet completed")
    
    pdf_bytes = generate_pdf(meeting)
    
    from fastapi.responses import Response
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="MOM_{meeting.subject}_{meeting.date}.pdf"'}
    )

@router.get("/meetings/{meeting_id}/download/docx")
def download_docx(meeting_id: str, db: Session = Depends(get_db)):
    """Download meeting as DOCX"""
    meeting = meeting_repository.get_meeting(db, meeting_id)
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    if meeting.status != "completed":
        raise HTTPException(status_code=400, detail="Meeting not yet completed")
    
    docx_bytes = generate_docx(meeting)
    
    from fastapi.responses import Response
    return Response(
        content=docx_bytes,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f'attachment; filename="MOM_{meeting.subject}_{meeting.date}.docx"'}
    )

@router.delete("/meetings/{meeting_id}")
def delete_meeting(meeting_id: str, db: Session = Depends(get_db)):
    """Delete a meeting"""
    meeting = meeting_repository.get_meeting(db, meeting_id)
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    db.delete(meeting)
    db.commit()
    return {"message": "Meeting deleted successfully", "meeting_id": meeting_id}

