# Real-Time Meeting Transcription Implementation Guide

## Overview

This guide outlines the implementation of real-time speech-to-text transcription for live meetings. The system captures audio in real-time, transcribes it as the meeting progresses, and generates a comprehensive MOM report at the end.

## Architecture

### Components

1. **Frontend (React)**
   - WebRTC MediaRecorder API for microphone capture
   - WebSocket client for real-time communication
   - Real-time transcript display
   - Live MOM updates

2. **Backend (FastAPI)**
   - WebSocket server for bidirectional communication
   - Streaming audio processing
   - Incremental transcription using OpenAI Whisper
   - Progressive MOM generation

3. **Technologies**
   - **WebRTC MediaRecorder**: Browser-based audio capture
   - **WebSockets**: Real-time bidirectional communication
   - **OpenAI Whisper API**: Streaming transcription
   - **OpenAI GPT-4o**: Incremental MOM analysis

## Implementation Steps

### Step 1: Backend WebSocket Server

Create a WebSocket endpoint that:
- Accepts audio chunks from the client
- Processes audio in real-time using OpenAI's streaming API
- Sends transcript updates back to the client
- Periodically updates the MOM as new content arrives

### Step 2: Real-Time Audio Capture (Frontend)

Implement:
- Microphone access using `navigator.mediaDevices.getUserMedia()`
- Audio chunking (send audio every 2-3 seconds)
- WebSocket connection management
- Error handling for microphone permissions

### Step 3: Streaming Transcription Service

Create a service that:
- Accepts audio chunks via WebSocket
- Uses OpenAI Whisper for transcription (note: Whisper doesn't support true streaming, so we'll use chunked processing)
- Alternative: Use OpenAI's real-time API (if available) or AssemblyAI/Deepgram for true streaming

### Step 4: Incremental MOM Generation

Implement:
- Buffer transcript segments
- Periodically analyze accumulated transcript (every 30-60 seconds)
- Update discussed points and action items incrementally
- Final comprehensive analysis at meeting end

### Step 5: Real-Time UI Updates

Frontend components:
- Live transcript display with auto-scroll
- Real-time status indicators
- Progressive MOM updates
- Meeting controls (start/stop/pause)

## Technical Considerations

### Audio Format
- **Format**: WebM or WAV
- **Sample Rate**: 16kHz (optimal for Whisper)
- **Chunk Size**: 2-3 seconds of audio
- **Bitrate**: 16-bit PCM

### Latency Optimization
- Process audio chunks in parallel when possible
- Use smaller chunks for lower latency (trade-off: accuracy)
- Cache and batch API calls when appropriate

### Error Handling
- Network disconnection recovery
- Microphone permission handling
- API rate limiting
- Audio quality issues

### Storage
- Store audio chunks temporarily
- Maintain full transcript in database
- Option to save full audio recording

## API Endpoints

### WebSocket
- `ws://localhost:8000/ws/meetings/{meeting_id}/stream` - Real-time audio streaming

### REST (New)
- `POST /api/meetings/live` - Start a live meeting session
- `POST /api/meetings/{id}/end` - End live meeting and generate final MOM
- `GET /api/meetings/{id}/transcript/live` - Get current transcript (for reconnection)

## Data Flow

1. **Meeting Start**
   - User clicks "Start Live Meeting"
   - Frontend requests microphone access
   - Backend creates meeting record with status="live"
   - WebSocket connection established

2. **During Meeting**
   - Audio chunks sent every 2-3 seconds
   - Backend processes chunks and transcribes
   - Transcript segments sent back to frontend
   - Every 30-60 seconds: incremental MOM update
   - Frontend displays live transcript and updates MOM

3. **Meeting End**
   - User clicks "End Meeting"
   - Final audio chunk processed
   - Complete transcript analyzed for final MOM
   - Status updated to "completed"
   - Full MOM available for download

## Alternative Approaches

### Option 1: OpenAI Whisper (Current)
- **Pros**: High accuracy, already integrated
- **Cons**: Not true streaming (requires full chunks)
- **Latency**: ~2-5 seconds per chunk

### Option 2: AssemblyAI Real-Time API
- **Pros**: True streaming, low latency (~200ms)
- **Cons**: Additional service, different API
- **Latency**: ~200-500ms

### Option 3: Deepgram Streaming API
- **Pros**: Real-time streaming, good accuracy
- **Cons**: Additional service
- **Latency**: ~300-800ms

### Option 4: OpenAI Realtime API (Beta)
- **Pros**: Official OpenAI solution, true streaming
- **Cons**: Beta, may have limitations
- **Latency**: Very low

## Recommended Implementation

For this project, we'll implement **Option 1** (OpenAI Whisper with chunked processing) as it:
- Uses existing infrastructure
- Maintains high accuracy
- Is cost-effective
- Can be upgraded to streaming APIs later

## Next Steps

See the implementation files:
- `backend/app/routers/websocket.py` - WebSocket endpoint
- `backend/app/services/realtime_transcription_service.py` - Real-time processing
- `frontend/src/components/LiveMeetingView.tsx` - Live meeting UI
- `frontend/src/hooks/useAudioRecorder.ts` - Audio capture hook


