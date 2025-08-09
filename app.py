#!/usr/bin/env python3
"""
Simplified Meeting Assistant Application
Main FastAPI application that handles file uploads, meeting types, and live suggestions.
"""

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Any
import tempfile
import os
from pathlib import Path
import uvicorn
import logging
import json
import time
from datetime import datetime

from simple_config import config
from simple_document_parser import SimpleDocumentParser
from simple_suggestion_engine import SimpleSuggestionEngine
from enhanced_suggestion_engine import EnhancedSuggestionEngine

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Meeting Assistant",
    description="Simple meeting assistant with live suggestions",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
document_parser = SimpleDocumentParser()
suggestion_engine = SimpleSuggestionEngine()
enhanced_suggestion_engine = EnhancedSuggestionEngine()

# In-memory storage for meeting sessions (in production, use Redis or a database)
meeting_sessions = {}

class MeetingSession:
    """Represents an active meeting session."""
    def __init__(self, session_id: str, meeting_type: str, context: str, files_info: List[Dict]):
        self.session_id = session_id
        self.meeting_type = meeting_type
        self.context = context
        self.files_info = files_info
        self.started_at = datetime.now()
        self.is_active = False
        self.transcript = []
        self.suggestions_history = []
    
    def add_transcript_entry(self, text: str, timestamp: float = None):
        """Add a transcript entry to the meeting."""
        if timestamp is None:
            timestamp = time.time()
        
        self.transcript.append({
            "text": text,
            "timestamp": timestamp,
            "formatted_time": datetime.fromtimestamp(timestamp).strftime("%H:%M:%S")
        })
    
    def get_context_summary(self) -> str:
        """Get a summary of the meeting context including recent transcript."""
        context_parts = [f"Meeting Type: {self.meeting_type}"]
        
        if self.context:
            context_parts.append(f"Document Context: {self.context}")
        
        if self.files_info:
            files_list = [f["filename"] for f in self.files_info]
            context_parts.append(f"Files: {', '.join(files_list)}")
        
        if self.transcript:
            recent_transcript = self.transcript[-5:]  # Last 5 entries
            transcript_text = "\n".join([f"[{entry['formatted_time']}] {entry['text']}" for entry in recent_transcript])
            context_parts.append(f"Recent Discussion:\n{transcript_text}")
        
        return "\n\n".join(context_parts)

# Mount static files
app.mount("/static", StaticFiles(directory="web"), name="static")

@app.get("/")
async def serve_index():
    """Serve the enhanced web interface."""
    return FileResponse("web/index_enhanced_v2.html")

@app.get("/simple")
async def serve_simple():
    """Serve the original simple interface."""
    return FileResponse("web/index.html")

@app.post("/upload-files")
async def upload_files(
    files: List[UploadFile] = File(None),
    meeting_type: str = Form(...)
):
    """Upload and process meeting files, prepare context. Files are optional for general conversations."""
    
    try:
        # Validate meeting type
        if meeting_type not in config.MEETING_TYPES:
            raise HTTPException(status_code=400, detail="Invalid meeting type")
        
        # Process uploaded files (if any)
        documents_text = ""
        files_info = []
        temp_files = []
        
        # Handle case when no files are uploaded (for general conversations)
        if files is None:
            files = []
        
        # Create upload directory if it doesn't exist (only if files were uploaded)
        if files:
            upload_dir = Path(config.UPLOAD_DIR)
            upload_dir.mkdir(exist_ok=True)
        
        for file in files:
            # Validate file type
            file_ext = Path(file.filename).suffix.lower()
            if file_ext not in config.ALLOWED_EXTENSIONS:
                continue
            
            # Save file temporarily for processing
            with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as temp_file:
                content = await file.read()
                temp_file.write(content)
                temp_files.append(temp_file.name)
                
                # Parse the file
                text = document_parser.parse_file(temp_file.name)
                if text:
                    documents_text += f"\n--- {file.filename} ---\n{text}\n"
                    files_info.append({
                        "filename": file.filename,
                        "size": len(content),
                        "type": file_ext,
                        "processed": True
                    })
                else:
                    files_info.append({
                        "filename": file.filename,
                        "size": len(content),
                        "type": file_ext,
                        "processed": False,
                        "error": "Could not parse file"
                    })
        
        # Clean up temporary files
        for temp_file in temp_files:
            try:
                os.unlink(temp_file)
            except:
                pass
        
        # Create session ID
        session_id = f"meeting_{int(time.time())}"
        
        # Store meeting context
        meeting_sessions[session_id] = MeetingSession(
            session_id=session_id,
            meeting_type=meeting_type,
            context=documents_text,
            files_info=files_info
        )
        
        logger.info(f"Created meeting session {session_id} with {len(files_info)} files")
        
        return {
            "session_id": session_id,
            "meeting_type": meeting_type,
            "files_processed": files_info,
            "context_length": len(documents_text),
            "ready_to_start": len([f for f in files_info if f.get("processed", False)]) > 0 or meeting_type == "general"
        }
        
    except Exception as e:
        logger.error(f"Error uploading files: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/create-general-session")
async def create_general_session(additional_context: str = Form("")):
    """Create a general conversation session without requiring file uploads."""
    
    try:
        # Create session ID
        session_id = f"meeting_{int(time.time())}"
        
        # Create meeting context from additional context
        documents_text = f"Additional Context from User:\n{additional_context}" if additional_context.strip() else ""
        
        # Store meeting context
        meeting_sessions[session_id] = MeetingSession(
            session_id=session_id,
            meeting_type="general",
            context=documents_text,
            files_info=[]
        )
        
        # Start the meeting immediately
        session = meeting_sessions[session_id]
        session.is_active = True
        
        # Initialize enhanced suggestion engine with context
        enhanced_suggestion_engine.set_context(documents_text, "general")
        
        logger.info(f"Created and started general conversation session {session_id}")
        
        return {
            "session_id": session_id,
            "meeting_type": "general",
            "status": "started",
            "files_processed": [],
            "context_length": len(documents_text),
            "ready_to_start": True,
            "started_at": session.started_at.isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error creating general session: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/start-meeting/{session_id}")
async def start_meeting(session_id: str, additional_context: str = Form("")):
    """Start a meeting session."""
    
    if session_id not in meeting_sessions:
        raise HTTPException(status_code=404, detail="Meeting session not found")
    
    session = meeting_sessions[session_id]
    session.is_active = True
    
    # Add additional context if provided
    if additional_context.strip():
        session.context += f"\n\nAdditional Context from User:\n{additional_context.strip()}"
    
    # Initialize suggestion engines with context
    suggestion_engine.set_context(session.context, session.meeting_type)
    enhanced_suggestion_engine.set_context(session.context, session.meeting_type)
    
    logger.info(f"Started meeting session {session_id}")
    
    return {
        "status": "started",
        "session_id": session_id,
        "meeting_type": session.meeting_type,
        "started_at": session.started_at.isoformat()
    }

@app.post("/add-transcript/{session_id}")
async def add_transcript(
    session_id: str,
    text: str = Form(...),
    get_suggestions: bool = Form(True)
):
    """Add transcript text and optionally get live suggestions."""
    
    if session_id not in meeting_sessions:
        raise HTTPException(status_code=404, detail="Meeting session not found")
    
    session = meeting_sessions[session_id]
    
    if not session.is_active:
        raise HTTPException(status_code=400, detail="Meeting session is not active")
    
    # Add to transcript
    session.add_transcript_entry(text)
    
    suggestions = []
    enhanced_result = {}
    
    if get_suggestions:
        # Update suggestion engine context with latest discussion
        full_context = session.get_context_summary()
        
        if session.meeting_type == 'general':
            # Use enhanced engine for general conversations
            enhanced_suggestion_engine.set_context(full_context, session.meeting_type)
            enhanced_result = enhanced_suggestion_engine.generate_enhanced_suggestions(text)
            suggestions = enhanced_result.get('suggestions', [])
        else:
            # Use standard engine for other meeting types
            suggestion_engine.set_context(full_context, session.meeting_type)
            suggestions = suggestion_engine.generate_suggestions(text)
        
        session.suggestions_history.extend(suggestions)
    
    response = {
        "transcript_added": True,
        "suggestions": suggestions,
        "transcript_length": len(session.transcript)
    }
    
    # Add enhanced features for general conversations
    if session.meeting_type == 'general' and enhanced_result:
        response.update({
            "fact_checks": enhanced_result.get('fact_checks', []),
            "topic_suggestions": enhanced_result.get('topic_suggestions', []),
            "conversation_flow": enhanced_result.get('conversation_flow', {}),
            "meta": enhanced_result.get('meta', {})
        })
    
    return response

@app.get("/meeting-status/{session_id}")
async def get_meeting_status(session_id: str):
    """Get current meeting status and recent activity."""
    
    if session_id not in meeting_sessions:
        raise HTTPException(status_code=404, detail="Meeting session not found")
    
    session = meeting_sessions[session_id]
    
    return {
        "session_id": session_id,
        "meeting_type": session.meeting_type,
        "is_active": session.is_active,
        "started_at": session.started_at.isoformat(),
        "transcript_entries": len(session.transcript),
        "files_count": len(session.files_info),
        "recent_transcript": session.transcript[-3:] if session.transcript else [],
        "recent_suggestions": session.suggestions_history[-3:] if session.suggestions_history else []
    }

@app.post("/stop-meeting/{session_id}")
async def stop_meeting(session_id: str):
    """Stop a meeting session."""
    
    if session_id not in meeting_sessions:
        raise HTTPException(status_code=404, detail="Meeting session not found")
    
    session = meeting_sessions[session_id]
    session.is_active = False
    
    logger.info(f"Stopped meeting session {session_id}")
    
    return {
        "status": "stopped",
        "session_id": session_id,
        "total_transcript_entries": len(session.transcript),
        "total_suggestions": len(session.suggestions_history)
    }

@app.post("/suggestions")
async def get_suggestions_legacy(
    files: List[UploadFile] = File(...),
    message: str = Form(...),
    meeting_type: str = Form(...)
):
    """Legacy endpoint for getting suggestions (kept for backward compatibility)."""
    
    try:
        # This is the old implementation - now redirects to new session-based flow
        # Create a temporary session
        upload_response = await upload_files(files, meeting_type)
        session_id = upload_response["session_id"]
        
        # Start the meeting
        await start_meeting(session_id, "")
        
        # Add transcript and get suggestions
        response = await add_transcript(session_id, message, True)
        
        return {
            "suggestions": response["suggestions"],
            "meeting_type": meeting_type,
            "files_processed": len(files),
            "session_id": session_id  # Include session ID for potential continuation
        }
        
    except Exception as e:
        logger.error(f"Error processing legacy suggestions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "openai_configured": config.is_api_key_configured(),
        "config_warnings": config.validate_config()
    }

@app.get("/meeting-types")
async def get_meeting_types():
    """Get available meeting types."""
    return config.MEETING_TYPES

def main():
    """Run the application."""
    print("🚀 Starting Meeting Assistant...")
    print(f"   📱 Web interface: http://{config.HOST}:{config.PORT}")
    print(f"   📁 Upload directory: {config.UPLOAD_DIR}")
    
    # Show configuration warnings
    warnings = config.validate_config()
    if warnings:
        print("\n⚠️  Configuration Warnings:")
        for warning in warnings:
            print(f"   • {warning}")
    
    if config.is_api_key_configured():
        print("   🤖 AI suggestions enabled")
    else:
        print("   🎭 Using mock suggestions (create .env file with OPENAI_API_KEY for AI suggestions)")
    
    print("\n📋 Usage:")
    print("   1. Open your browser to the web interface")
    print("   2. Upload meeting documents (PDF, DOCX, or TXT)")
    print("   3. Select your meeting type")
    print("   4. Start typing what's being discussed")
    print("   5. Get live suggestions to help with your responses")
    
    uvicorn.run(
        app,
        host=config.HOST,
        port=config.PORT,
        log_level="info"
    )

if __name__ == "__main__":
    main()
