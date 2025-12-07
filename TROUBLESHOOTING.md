# Troubleshooting Guide

## Common Terminal Errors

### 1. Import Errors

**Error:** `ModuleNotFoundError: No module named 'app.routers.websocket'`

**Solution:**
```bash
# Make sure you're in the backend directory
cd backend

# Check if the file exists
ls app/routers/websocket.py

# If missing, the file needs to be created (already done)
```

### 2. WebSocket Connection Errors

**Error:** `AttributeError: 'NoneType' object has no attribute 'send_json'`

**Solution:** This happens when WebSocket connection is lost. The code now handles this, but if you see this:
- Check if backend server is running
- Verify WebSocket endpoint is accessible
- Check browser console for connection errors

### 3. Database Connection Errors

**Error:** `sqlalchemy.exc.OperationalError: no such table: meetings`

**Solution:**
```bash
cd backend
python -c "from app.database import Base, engine; Base.metadata.create_all(bind=engine)"
```

### 4. OpenAI API Errors

**Error:** `openai.OpenAIError: The api_key client option must be set`

**Solution:**
```bash
# Windows PowerShell
$env:OPENAI_API_KEY="your-api-key-here"

# Windows CMD
set OPENAI_API_KEY=your-api-key-here

# Linux/Mac
export OPENAI_API_KEY=your-api-key-here
```

### 5. Port Already in Use

**Error:** `OSError: [Errno 48] Address already in use`

**Solution:**
```bash
# Find process using port 8000
# Windows
netstat -ano | findstr :8000

# Kill the process (replace PID with actual process ID)
taskkill /PID <PID> /F

# Or change port in run.py
```

### 6. WebSocket Handshake Errors

**Error:** `WebSocket handshake failed`

**Solution:**
- Check CORS settings in `backend/app/main.py`
- Ensure frontend URL matches: `http://localhost:5173`
- Verify WebSocket URL uses `ws://` not `http://`

## Debugging Steps

1. **Check Backend Logs:**
   ```bash
   cd backend
   python run.py
   ```
   Look for any error messages when starting

2. **Check Frontend Console:**
   - Open browser DevTools (F12)
   - Check Console tab for errors
   - Check Network tab for failed requests

3. **Test WebSocket Connection:**
   ```javascript
   // In browser console
   const ws = new WebSocket('ws://localhost:8000/ws/meetings/test/stream');
   ws.onopen = () => console.log('Connected');
   ws.onerror = (e) => console.error('Error:', e);
   ```

4. **Test API Endpoints:**
   ```bash
   # Test if backend is running
   curl http://localhost:8000/
   
   # Test meetings endpoint
   curl http://localhost:8000/api/meetings
   ```

## Quick Fixes

### Restart Everything
```bash
# Stop backend (Ctrl+C)
# Stop frontend (Ctrl+C)

# Restart backend
cd backend
python run.py

# Restart frontend (new terminal)
cd frontend
npm run dev
```

### Clear Browser Cache
- Hard refresh: Ctrl+Shift+R (Windows) or Cmd+Shift+R (Mac)
- Or clear browser cache completely

### Reinstall Dependencies
```bash
# Backend
cd backend
pip install -r requirements.txt

# Frontend
cd frontend
npm install
```

## Still Having Issues?

1. Share the **exact error message** from terminal
2. Share browser console errors (F12 → Console)
3. Check if backend server starts without errors
4. Verify all environment variables are set


