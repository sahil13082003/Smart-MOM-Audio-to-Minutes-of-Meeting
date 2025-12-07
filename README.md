# Smart Meeting MOM Generator

A full-stack application for generating Meeting Minutes of Meeting (MOM) from audio recordings using AI.

## Features

- 🎧 Upload audio files (up to 2 hours) for meeting transcription
- 🎙️ Live meeting recording with real-time transcription
- 🤖 AI-powered summarization using Groq (Whisper + Llama 3.3)
- 📄 Download MOM as PDF or Word documents
- 🔍 View and search previous meetings
- 🗑️ Delete meetings
- 🌐 Multi-language support (English, Hindi, Hinglish)
- ⚡ Real-time status updates during processing

## Tech Stack

### Backend
- FastAPI
- SQLAlchemy + SQLite
- Groq API (Whisper for transcription, Llama 3.3 for summarization)
- ReportLab (PDF generation)
- python-docx (Word document generation)
- WebSocket for real-time communication

### Frontend
- React + TypeScript
- Vite
- Tailwind CSS
- Axios
- WebSocket client

## Setup

### Prerequisites
- Python 3.11+
- Node.js 18+
- Groq API Key (free at https://console.groq.com)

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Unix/macOS:
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create `.env` file:
```bash
GROQ_API_KEY=your_groq_api_key_here
```

5. Run the server:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Run the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:5173`

## API Endpoints

- `POST /api/meetings` - Create a new meeting (multipart/form-data)
- `POST /api/meetings/live` - Create a live meeting session
- `POST /api/meetings/{id}/end` - End a live meeting
- `GET /api/meetings` - Get all meetings
- `GET /api/meetings/{id}` - Get a specific meeting
- `DELETE /api/meetings/{id}` - Delete a meeting
- `GET /api/meetings/{id}/download/pdf` - Download meeting as PDF
- `GET /api/meetings/{id}/download/docx` - Download meeting as Word document
- `WS /ws/meetings/{id}/stream` - WebSocket for live audio streaming

## Usage

### Upload Audio File
1. Start both backend and frontend servers
2. Click "Upload Audio File" mode
3. Upload an audio file, enter the subject, and optionally set date/time
4. Click "Generate MOM" to start processing
5. The system will transcribe the audio and generate a summary
6. Once completed, view the MOM and download as PDF or Word

### Live Meeting
1. Click "Live Meeting" mode
2. Enter meeting subject
3. Click "Start Live Meeting"
4. Allow microphone access
5. Speak continuously (audio is captured every 5 seconds)
6. Click "End Meeting" when done
7. View the generated MOM with discussed points and action items

## Features in Detail

### Real-time Transcription
- Audio is captured in 5-second chunks
- Sent to Groq Whisper API for transcription
- Transcripts appear in real-time on the UI
- Supports English, Hindi, and Hinglish

### AI-Powered MOM Generation
- Uses Llama 3.3 70B model
- Extracts discussed points
- Identifies action items with owners and due dates
- Updates incrementally during live meetings

### Document Export
- PDF export with professional formatting
- Word document export for editing
- Includes all meeting details, discussed points, and action items

## Notes

- Audio files are processed asynchronously in the background
- The frontend polls the API every 3 seconds to check processing status
- Maximum audio file size: 200MB (approximately 2 hours)
- Live meetings require microphone permissions
- Groq API provides free tier with generous limits

## Troubleshooting

### Microphone not working in live meeting
- Ensure browser has microphone permissions
- Check browser console for errors
- Try speaking continuously for 5+ seconds
- Verify WebSocket connection is established

### Transcription not working
- Verify Groq API key is set correctly in `.env`
- Check backend logs for errors
- Ensure audio file format is supported (MP3, WAV, WebM)

### Empty discussed points/action items
- Ensure audio contains actual meeting conversation
- Very short audio (< 30 seconds) may not generate meaningful results
- Check that transcript was generated successfully

## License

MIT

## Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you would like to change.
