# Live Meeting Setup Instructions

## Issue: No Transcripts Being Generated

The audio chunks are being sent successfully, but transcripts aren't coming back. Here's what to check:

### 1. Set OpenAI API Key

The backend needs your OpenAI API key to use Whisper for transcription.

**Windows (Command Prompt):**
```cmd
set OPENAI_API_KEY=your_actual_api_key_here
```

**Windows (PowerShell):**
```powershell
$env:OPENAI_API_KEY="your_actual_api_key_here"
```

Then restart the backend server:
```cmd
cd backend
uvicorn app.main:app --reload
```

### 2. Check Backend Console

Look at your backend console for error messages. You should see:
- "WebSocket connection accepted for meeting..."
- "Received audio chunk for meeting..."
- "Processing audio chunk..."
- "Starting transcription..."
- "Transcript received: ..."

If you see errors about OpenAI API, that confirms the API key issue.

### 3. Audio Chunk Size

The current setup sends 2-second chunks. Whisper works better with longer audio (5-10 seconds minimum).

To fix this, change line 200 in `LiveMeetingView.tsx`:
```typescript
mediaRecorder.start(5000) // Changed from 2000 to 5000 (5 seconds)
```

### 4. Test with Longer Speech

Speak continuously for at least 5-10 seconds to ensure there's enough audio content for Whisper to transcribe.

## Changes Made

1. ✅ Fixed WebSocket connection (now connects properly)
2. ✅ Fixed recording state indicator (shows "Recording" when active)
3. ✅ Fixed end meeting endpoint (accepts processing/completed status)
4. ✅ Added debug logging to audio processing

## Next Steps

1. Set your OPENAI_API_KEY environment variable
2. Restart the backend server
3. Try starting a live meeting again
4. Speak for 5-10 seconds continuously
5. Check backend console for transcription logs
