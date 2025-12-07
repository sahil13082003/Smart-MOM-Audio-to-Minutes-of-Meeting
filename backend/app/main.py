from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routers import meetings, websocket, debug
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Smart Meeting MOM Generator API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Include routers
app.include_router(meetings.router, prefix="/api", tags=["meetings"])
app.include_router(websocket.router, tags=["websocket"])
app.include_router(debug.router, prefix="/api", tags=["debug"])

@app.get("/")
async def root():
    return {"message": "Smart Meeting MOM Generator API"}

