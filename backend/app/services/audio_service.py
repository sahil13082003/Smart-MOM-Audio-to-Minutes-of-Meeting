import os
import tempfile
from typing import AsyncGenerator
import httpx
from groq import Groq
from app.services.debug_helper import log_audio_file_info

def get_groq_client():
    """Get Groq client, initializing it lazily with the API key from environment."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY environment variable is not set")
    return Groq(api_key=api_key)

async def process_audio_chunks(audio_file_path: str) -> str:
    """
    Process audio file in chunks using OpenAI Whisper API.
    Returns the full transcript.
    """
    try:
        print(f"[AUDIO_SERVICE] Processing audio file: {audio_file_path}")
        log_audio_file_info(audio_file_path)
        
        # Check if file exists and has content
        if not os.path.exists(audio_file_path):
            print(f"[AUDIO_SERVICE] ERROR: File does not exist: {audio_file_path}")
            raise Exception(f"Audio file not found: {audio_file_path}")
        
        file_size = os.path.getsize(audio_file_path)
        print(f"[AUDIO_SERVICE] File size: {file_size} bytes")
        
        if file_size == 0:
            print(f"[AUDIO_SERVICE] ERROR: File is empty: {audio_file_path}")
            raise Exception(f"Audio file is empty: {audio_file_path}")
        
        # Check API key
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            print(f"[AUDIO_SERVICE] ERROR: GROQ_API_KEY not set")
            raise ValueError("GROQ_API_KEY environment variable is not set")
        
        print(f"[AUDIO_SERVICE] API key found: {api_key[:10]}...")
        
        print(f"[AUDIO_SERVICE] Using Groq REST API for transcription")
        
        # Use Groq REST API directly for audio transcription
        url = "https://api.groq.com/openai/v1/audio/transcriptions"
        headers = {
            "Authorization": f"Bearer {api_key}"
        }
        
        with open(audio_file_path, "rb") as audio_file:
            print(f"[AUDIO_SERVICE] Sending to Groq Whisper API...")
            try:
                files = {
                    "file": (os.path.basename(audio_file_path), audio_file, "audio/mpeg")
                }
                data = {
                    "model": "whisper-large-v3",
                    "response_format": "text",
                    "language": "en"  # Auto-detect English, Hindi, or Hinglish
                }
                
                with httpx.Client(timeout=300.0) as client:
                    response = client.post(url, headers=headers, files=files, data=data)
                    response.raise_for_status()
                    transcript = response.text
                
                print(f"[AUDIO_SERVICE] Groq Whisper API call successful")
            except Exception as api_error:
                print(f"[AUDIO_SERVICE] Groq Whisper API error: {str(api_error)}")
                raise api_error
        
        print(f"[AUDIO_SERVICE] Transcript received: '{transcript[:100] if transcript else 'Empty'}...'")
        print(f"[AUDIO_SERVICE] Transcript length: {len(transcript) if transcript else 0} characters")
        
        if not transcript or not transcript.strip():
            print(f"[AUDIO_SERVICE] WARNING: Empty transcript returned from Whisper")
            return ""
        
        return transcript.strip()
        
    except Exception as e:
        print(f"[AUDIO_SERVICE] ERROR: Audio processing failed: {str(e)}")
        import traceback
        print(f"[AUDIO_SERVICE] Full traceback: {traceback.format_exc()}")
        raise Exception(f"Audio processing failed: {str(e)}")

