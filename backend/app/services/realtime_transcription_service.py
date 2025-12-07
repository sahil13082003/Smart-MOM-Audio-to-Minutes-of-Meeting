import os
import time
from typing import List, Dict
from datetime import datetime
from app.services.audio_service import get_groq_client, process_audio_chunks
from app.services.mom_generation_service import generate_mom_from_transcript

class RealtimeTranscriptionService:
    """
    Service for handling real-time transcription and incremental MOM generation.
    """
    
    def __init__(self, meeting_id: str, subject: str, date: str, time: str):
        self.meeting_id = meeting_id
        self.subject = subject
        self.date = date
        self.time = time
        self.transcript_segments: List[str] = []
        self.start_time = datetime.now()
        self.last_mom_update = datetime.now()
        self.mom_update_interval = 60  # Update MOM every 60 seconds
        
    def get_full_transcript(self) -> str:
        """Get the complete transcript accumulated so far"""
        return " ".join(self.transcript_segments)
    
    def get_current_time(self) -> str:
        """Get current timestamp in HH:MM:SS format"""
        elapsed = datetime.now() - self.start_time
        total_seconds = int(elapsed.total_seconds())
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    
    async def transcribe_chunk(self, audio_file_path: str) -> str:
        """
        Transcribe a single audio chunk.
        Returns the transcript segment.
        """
        try:
            print(f"[REALTIME_SERVICE] Starting transcription for chunk: {audio_file_path}")
            transcript = await process_audio_chunks(audio_file_path)
            print(f"[REALTIME_SERVICE] Transcription result: '{transcript[:100] if transcript else 'None'}...'")
            
            if transcript and transcript.strip():
                self.transcript_segments.append(transcript.strip())
                print(f"[REALTIME_SERVICE] Added segment to transcript. Total segments: {len(self.transcript_segments)}")
                print(f"[REALTIME_SERVICE] Current full transcript length: {len(self.get_full_transcript())} chars")
                return transcript.strip()
            else:
                print(f"[REALTIME_SERVICE] Empty transcript returned, not adding to segments")
            return ""
        except Exception as e:
            print(f"[REALTIME_SERVICE] ERROR transcribing chunk: {str(e)}")
            import traceback
            print(f"[REALTIME_SERVICE] Full traceback: {traceback.format_exc()}")
            return ""
    
    def should_update_mom(self) -> bool:
        """
        Determine if MOM should be updated based on time interval.
        """
        elapsed = (datetime.now() - self.last_mom_update).total_seconds()
        return elapsed >= self.mom_update_interval
    
    async def update_mom(self, transcript: str) -> Dict:
        """
        Generate or update MOM with current transcript.
        This is called periodically during the meeting.
        """
        try:
            # Generate MOM from current transcript
            mom_data = await generate_mom_from_transcript(
                transcript, self.subject, self.date, self.time
            )
            self.last_mom_update = datetime.now()
            return mom_data
        except Exception as e:
            print(f"Error updating MOM: {str(e)}")
            return {
                "discussedPoints": [],
                "actionItems": []
            }
    
    async def generate_final_mom(self, transcript: str) -> Dict:
        """
        Generate final comprehensive MOM at the end of the meeting.
        This performs a more thorough analysis.
        """
        try:
            print(f"[REALTIME_SERVICE] Generating final MOM...")
            print(f"[REALTIME_SERVICE] Transcript length: {len(transcript)} characters")
            print(f"[REALTIME_SERVICE] Transcript preview: '{transcript[:200]}...'")
            print(f"[REALTIME_SERVICE] Meeting details - Subject: {self.subject}, Date: {self.date}, Time: {self.time}")
            
            if not transcript or not transcript.strip():
                print(f"[REALTIME_SERVICE] WARNING: Empty transcript provided for final MOM generation")
                return {
                    "discussedPoints": [],
                    "actionItems": []
                }
            
            # Use the same service but with full context
            mom_data = await generate_mom_from_transcript(
                transcript, self.subject, self.date, self.time
            )
            
            print(f"[REALTIME_SERVICE] Final MOM generated successfully")
            print(f"[REALTIME_SERVICE] Discussed points: {len(mom_data.get('discussedPoints', []))}")
            print(f"[REALTIME_SERVICE] Action items: {len(mom_data.get('actionItems', []))}")
            
            return mom_data
        except Exception as e:
            print(f"[REALTIME_SERVICE] ERROR generating final MOM: {str(e)}")
            import traceback
            print(f"[REALTIME_SERVICE] Full traceback: {traceback.format_exc()}")
            return {
                "discussedPoints": [],
                "actionItems": []
            }


