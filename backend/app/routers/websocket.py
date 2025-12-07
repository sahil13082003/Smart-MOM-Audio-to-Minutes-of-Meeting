from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Dict
import json
import asyncio
import base64
import tempfile
import os

from app.database import get_db, SessionLocal
from app.models import Meeting
from app.services import meeting_repository
from app.services.realtime_transcription_service import RealtimeTranscriptionService
from app.services.debug_helper import check_environment_status, log_audio_file_info

router = APIRouter()

# Store active WebSocket connections
active_connections: Dict[str, WebSocket] = {}
# Store transcription services for each meeting
transcription_services: Dict[str, RealtimeTranscriptionService] = {}

@router.websocket("/ws/meetings/{meeting_id}/stream")
async def websocket_audio_stream(websocket: WebSocket, meeting_id: str):
    """
    WebSocket endpoint for real-time audio streaming and transcription.
    
    Message format from client:
    {
        "type": "audio_chunk",
        "data": "base64_encoded_audio_data",
        "format": "webm" | "wav"
    }
    
    Message format to client:
    {
        "type": "transcript" | "mom_update" | "error",
        "data": {...}
    }
    """
    try:
        await websocket.accept()
        print(f"WebSocket connection accepted for meeting {meeting_id}")
        active_connections[meeting_id] = websocket
    except Exception as e:
        print(f"Error accepting WebSocket connection: {str(e)}")
        return
    
    # Verify meeting exists
    db = SessionLocal()
    try:
        meeting = meeting_repository.get_meeting(db, meeting_id)
        if not meeting:
            print(f"Meeting {meeting_id} not found")
            try:
                await websocket.send_json({
                    "type": "error",
                    "data": {"message": "Meeting not found"}
                })
                await websocket.close()
            except:
                pass
            return
        
        # Check environment status
        print(f"[WEBSOCKET] Checking environment status for meeting {meeting_id}")
        env_status = check_environment_status()
        print(f"[WEBSOCKET] Environment status: {env_status}")
        
        if not env_status["groq_api_key_set"]:
            await websocket.send_json({
                "type": "error",
                "data": {"message": f"Groq API key not configured: {env_status['error_message']}"}
            })
            await websocket.close()
            return
        
        # Initialize transcription service for this meeting
        transcription_service = RealtimeTranscriptionService(
            meeting_id=meeting_id,
            subject=meeting.subject,
            date=meeting.date.isoformat(),
            time=meeting.time.strftime("%H:%M")
        )
        transcription_services[meeting_id] = transcription_service
        
        # Update meeting status to "live"
        meeting_repository.update_meeting(db, meeting_id, status="live")
        
        await websocket.send_json({
            "type": "connected",
            "data": {"message": "Connected to meeting stream", "meeting_id": meeting_id}
        })
        
    except Exception as e:
        await websocket.send_json({
            "type": "error",
            "data": {"message": f"Error initializing meeting: {str(e)}"}
        })
        await websocket.close()
        return
    finally:
        db.close()
    
    try:
        while True:
            # Receive audio chunk from client
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message.get("type") == "audio_chunk":
                # Decode base64 audio data
                try:
                    audio_data = base64.b64decode(message.get("data"))
                    audio_format = message.get("format", "webm")
                    print(f"Received audio chunk for meeting {meeting_id}: {len(audio_data)} bytes, format: {audio_format}")
                    
                    # Process audio chunk asynchronously
                    asyncio.create_task(
                        process_audio_chunk(
                            meeting_id,
                            audio_data,
                            audio_format,
                            transcription_service
                        )
                    )
                except Exception as e:
                    print(f"Error processing audio chunk message: {str(e)}")
                    await websocket.send_json({
                        "type": "error",
                        "data": {"message": f"Error processing audio chunk: {str(e)}"}
                    })
            
            elif message.get("type") == "end_meeting":
                # End meeting and generate final MOM
                await end_live_meeting(meeting_id, transcription_service)
                break
            
            elif message.get("type") == "ping":
                # Keep-alive ping
                await websocket.send_json({"type": "pong"})
                
    except WebSocketDisconnect:
        print(f"Client disconnected from meeting {meeting_id}")
    except Exception as e:
        print(f"Error in WebSocket connection: {str(e)}")
        await websocket.send_json({
            "type": "error",
            "data": {"message": f"Error: {str(e)}"}
        })
    finally:
        # Cleanup
        if meeting_id in active_connections:
            del active_connections[meeting_id]
        if meeting_id in transcription_services:
            del transcription_services[meeting_id]
        
        # Update meeting status
        db = SessionLocal()
        try:
            meeting = meeting_repository.get_meeting(db, meeting_id)
            if meeting and meeting.status == "live":
                meeting_repository.update_meeting(db, meeting_id, status="processing")
        finally:
            db.close()

async def process_audio_chunk(
    meeting_id: str,
    audio_data: bytes,
    audio_format: str,
    transcription_service: RealtimeTranscriptionService
):
    """Process a single audio chunk and send transcript back"""
    try:
        print(f"[WEBSOCKET] Processing audio chunk for meeting {meeting_id}, size: {len(audio_data)} bytes, format: {audio_format}")
        
        if len(audio_data) == 0:
            print(f"[WEBSOCKET] WARNING: Empty audio data received for meeting {meeting_id}")
            return
        
        # Skip very small chunks (less than 10KB) as they likely don't contain meaningful audio
        if len(audio_data) < 10000:
            print(f"[WEBSOCKET] WARNING: Audio chunk too small ({len(audio_data)} bytes), skipping transcription")
            return
        
        # Save audio chunk temporarily
        suffix = f".{audio_format}"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
            tmp_file.write(audio_data)
            tmp_file_path = tmp_file.name
        
        print(f"[WEBSOCKET] Saved audio chunk to: {tmp_file_path}")
        log_audio_file_info(tmp_file_path)
        
        try:
            # Transcribe audio chunk
            print(f"[WEBSOCKET] Starting transcription for meeting {meeting_id}...")
            print(f"[WEBSOCKET] Current transcript segments: {len(transcription_service.transcript_segments)}")
            transcript_segment = await transcription_service.transcribe_chunk(tmp_file_path)
            print(f"[WEBSOCKET] Transcription result: '{transcript_segment[:100] if transcript_segment else 'None'}...'")
            print(f"[WEBSOCKET] Total transcript segments now: {len(transcription_service.transcript_segments)}")
            
            if transcript_segment and transcript_segment.strip():
                # Send transcript to client
                websocket = active_connections.get(meeting_id)
                if websocket:
                    print(f"[WEBSOCKET] Sending transcript to client for meeting {meeting_id}")
                    try:
                        await websocket.send_json({
                            "type": "transcript",
                            "data": {
                                "text": transcript_segment,
                                "timestamp": transcription_service.get_current_time()
                            }
                        })
                        print(f"[WEBSOCKET] Transcript sent successfully")
                    except Exception as send_error:
                        print(f"[WEBSOCKET] Error sending transcript: {str(send_error)}")
                else:
                    print(f"[WEBSOCKET] WARNING: No active WebSocket connection for meeting {meeting_id}")
                
                # Check if we should update MOM (every 30-60 seconds of transcript)
                if transcription_service.should_update_mom():
                    print(f"[WEBSOCKET] Updating MOM for meeting {meeting_id}")
                    await update_mom_incrementally(meeting_id, transcription_service)
            else:
                print(f"[WEBSOCKET] No transcript generated for meeting {meeting_id} (might be silence, too short, or processing error)")
        
        finally:
            # Clean up temp file
            if os.path.exists(tmp_file_path):
                os.unlink(tmp_file_path)
                print(f"[WEBSOCKET] Cleaned up temp file: {tmp_file_path}")
    
    except Exception as e:
        import traceback
        print(f"[WEBSOCKET] ERROR processing audio chunk for meeting {meeting_id}: {str(e)}")
        print(f"[WEBSOCKET] Full traceback: {traceback.format_exc()}")
        websocket = active_connections.get(meeting_id)
        if websocket:
            await websocket.send_json({
                "type": "error",
                "data": {"message": f"Error processing audio: {str(e)}"}
            })

async def update_mom_incrementally(
    meeting_id: str,
    transcription_service: RealtimeTranscriptionService
):
    """Update MOM with accumulated transcript"""
    try:
        # Get current full transcript
        full_transcript = transcription_service.get_full_transcript()
        
        # Generate/update MOM
        mom_data = await transcription_service.update_mom(full_transcript)
        
        # Update database
        db = SessionLocal()
        try:
            meeting_repository.update_meeting(
                db,
                meeting_id,
                transcript=full_transcript,
                discussed_points=mom_data["discussedPoints"],
                action_items=mom_data["actionItems"]
            )
        finally:
            db.close()
        
        # Send MOM update to client
        websocket = active_connections.get(meeting_id)
        if websocket:
            await websocket.send_json({
                "type": "mom_update",
                "data": {
                    "discussedPoints": mom_data["discussedPoints"],
                    "actionItems": mom_data["actionItems"]
                }
            })
    
    except Exception as e:
        print(f"Error updating MOM: {str(e)}")

async def end_live_meeting(
    meeting_id: str,
    transcription_service: RealtimeTranscriptionService
):
    """End live meeting and generate final MOM"""
    try:
        print(f"[WEBSOCKET] Ending live meeting {meeting_id}")
        
        # Get final transcript
        final_transcript = transcription_service.get_full_transcript()
        print(f"[WEBSOCKET] Final transcript length: {len(final_transcript)} characters")
        print(f"[WEBSOCKET] Final transcript preview: '{final_transcript[:200]}...'")
        print(f"[WEBSOCKET] Total transcript segments: {len(transcription_service.transcript_segments)}")
        
        if not final_transcript or not final_transcript.strip():
            print(f"[WEBSOCKET] WARNING: No transcript available for meeting {meeting_id}")
            # Still try to generate MOM with empty transcript to get proper error handling
        
        # Generate final MOM
        print(f"[WEBSOCKET] Generating final MOM for meeting {meeting_id}")
        final_mom = await transcription_service.generate_final_mom(final_transcript)
        print(f"[WEBSOCKET] Final MOM generated - Points: {len(final_mom['discussedPoints'])}, Actions: {len(final_mom['actionItems'])}")
        
        # Update database
        print(f"[WEBSOCKET] Updating database for meeting {meeting_id}")
        db = SessionLocal()
        try:
            meeting_repository.update_meeting(
                db,
                meeting_id,
                transcript=final_transcript,
                discussed_points=final_mom["discussedPoints"],
                action_items=final_mom["actionItems"],
                status="completed"
            )
            print(f"[WEBSOCKET] Database updated successfully")
        finally:
            db.close()
        
        # Send final update to client
        websocket = active_connections.get(meeting_id)
        if websocket:
            print(f"[WEBSOCKET] Sending final update to client")
            await websocket.send_json({
                "type": "meeting_ended",
                "data": {
                    "discussedPoints": final_mom["discussedPoints"],
                    "actionItems": final_mom["actionItems"],
                    "transcript": final_transcript
                }
            })
            print(f"[WEBSOCKET] Final update sent to client")
        else:
            print(f"[WEBSOCKET] WARNING: No active WebSocket connection for meeting {meeting_id}")
    
    except Exception as e:
        print(f"[WEBSOCKET] ERROR ending meeting {meeting_id}: {str(e)}")
        import traceback
        print(f"[WEBSOCKET] Full traceback: {traceback.format_exc()}")
        
        # Update status to failed
        db = SessionLocal()
        try:
            meeting_repository.update_meeting(db, meeting_id, status="failed")
            print(f"[WEBSOCKET] Meeting status updated to failed")
        finally:
            db.close()
        
        # Send error to client
        websocket = active_connections.get(meeting_id)
        if websocket:
            await websocket.send_json({
                "type": "error",
                "data": {"message": f"Failed to end meeting: {str(e)}"}
            })

