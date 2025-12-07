# Real-Time Transcription Setup Instructions

## Overview

The real-time transcription system has been implemented! This allows you to capture and transcribe meetings in real-time as they happen, rather than processing pre-recorded audio files.

## What Was Implemented

### Backend Components

1. **WebSocket Router** (`backend/app/routers/websocket.py`)
   - WebSocket endpoint: `ws://localhost:8000/ws/meetings/{meeting_id}/stream`
   - Handles real-time audio streaming
   - Processes audio chunks and sends transcript updates
   - Manages incremental MOM updates

2. **Real-Time Transcription Service** (`backend/app/services/realtime_transcription_service.py`)
   - Manages transcript accumulation
   - Handles incremental MOM generation (every 60 seconds)
   - Generates final comprehensive MOM at meeting end

3. **New API Endpoints**
   - `POST /api/meetings/live` - Create a live meeting session
   - `POST /api/meetings/{id}/end` - End a live meeting

### Frontend Components

1. **LiveMeetingView** (`frontend/src/components/LiveMeetingView.tsx`)
   - Complete UI for live meetings
   - Real-time transcript display
   - Live MOM updates
   - Meeting controls (start/end)

2. **Custom Hooks**
   - `useAudioRecorder.ts` - Audio capture from microphone
   - `useWebSocket.ts` - WebSocket connection management

3. **Updated App.tsx**
   - Mode toggle between "Upload Audio File" and "Live Meeting"
   - Seamless switching between modes

## How to Use

### Starting a Live Meeting

1. **Start the backend server:**
   ```bash
   cd backend
   python run.py
   ```

2. **Start the frontend:**
   ```bash
   cd frontend
   npm install  # If not done already
   npm run dev
   ```

3. **In the browser:**
   - Click the "Live Meeting" tab
   - Enter a meeting subject
   - Click "Start Live Meeting"
   - Grant microphone permissions when prompted
   - The meeting will start transcribing in real-time!

### During the Meeting

- **Live Transcript**: Appears in real-time as you speak
- **MOM Updates**: Automatically updates every 60 seconds with:
  - Discussed Points
  - Action Items
- **Connection Status**: Green dot indicates active connection

### Ending the Meeting

- Click "End Meeting" button
- System will:
  - Process final audio chunk
  - Generate comprehensive final MOM
  - Save everything to database
  - Make it available for download (PDF/Word)

## Technical Details

### Audio Processing

- **Format**: WebM with Opus codec
- **Sample Rate**: 16kHz (optimal for Whisper)
- **Chunk Size**: 2 seconds of audio
- **Latency**: ~2-5 seconds per chunk (due to Whisper processing)

### WebSocket Communication

**Client → Server:**
```json
{
  "type": "audio_chunk",
  "data": "base64_encoded_audio",
  "format": "webm"
}
```

**Server → Client:**
```json
{
  "type": "transcript",
  "data": {
    "text": "transcribed text",
    "timestamp": "00:01:23"
  }
}
```

### MOM Update Frequency

- **Incremental Updates**: Every 60 seconds during the meeting
- **Final Update**: Comprehensive analysis at meeting end

## Limitations & Considerations

### Current Implementation (OpenAI Whisper)

- **Latency**: 2-5 seconds per chunk (not true real-time)
- **Accuracy**: Very high
- **Cost**: Pay-per-minute of audio

### Future Improvements

For true real-time streaming (< 1 second latency), consider:

1. **AssemblyAI Real-Time API**
   - True streaming
   - ~200ms latency
   - Requires API key

2. **Deepgram Streaming API**
   - Real-time streaming
   - ~300-800ms latency
   - Good accuracy

3. **OpenAI Realtime API (Beta)**
   - Official OpenAI solution
   - Very low latency
   - Currently in beta

## Troubleshooting

### Microphone Not Working

- Check browser permissions
- Ensure HTTPS (required for microphone access in production)
- Try a different browser (Chrome recommended)

### WebSocket Connection Issues

- Verify backend is running on port 8000
- Check CORS settings in `backend/app/main.py`
- Check browser console for errors

### No Transcript Appearing

- Verify OPENAI_API_KEY is set
- Check backend logs for errors
- Ensure audio chunks are being sent (check Network tab)

## Testing

1. **Test Audio Capture:**
   - Start a live meeting
   - Speak clearly
   - Check if transcript appears after 2-5 seconds

2. **Test MOM Updates:**
   - Let meeting run for 60+ seconds
   - Check if discussed points/action items appear

3. **Test Meeting End:**
   - End meeting
   - Verify final MOM is generated
   - Check if meeting appears in list with "completed" status

## Next Steps

1. **Improve Latency**: Integrate AssemblyAI or Deepgram for true streaming
2. **Add Features**:
   - Speaker identification
   - Timestamps for each transcript segment
   - Meeting recording download
   - Multiple participants support
3. **Production Deployment**:
   - Use HTTPS (required for microphone)
   - Add authentication
   - Scale WebSocket connections
   - Add monitoring/logging

## Files Created/Modified

### New Files
- `backend/app/routers/websocket.py`
- `backend/app/services/realtime_transcription_service.py`
- `frontend/src/components/LiveMeetingView.tsx`
- `frontend/src/hooks/useAudioRecorder.ts`
- `frontend/src/hooks/useWebSocket.ts`
- `REALTIME_IMPLEMENTATION_GUIDE.md`
- `REALTIME_SETUP.md`

### Modified Files
- `backend/app/main.py` - Added WebSocket router
- `backend/app/routers/meetings.py` - Added live meeting endpoints
- `frontend/src/App.tsx` - Added mode toggle
- `frontend/src/types.ts` - Added "live" status
- `frontend/src/services/api.ts` - Added live meeting API functions


