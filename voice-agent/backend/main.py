import os
import time
import shutil
import base64
import logging
import traceback
from datetime import datetime
from typing import List, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, UploadFile, File, HTTPException, Request
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from . import config
from .voice.stt import WhisperSTT
from .voice.tts import GoogleTTS
from .graph.agent import run_agent
from .tools.doc_qa import DocQATool
from .tools.memory import MemoryTool

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# State containers
models = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Load models
    logger.info("Loading AI models (Whisper, Gemini, TTS)...")
    try:
        models["stt"] = WhisperSTT()
        models["tts"] = GoogleTTS()
        models["doc_qa"] = DocQATool()
        models["memory"] = MemoryTool()
        logger.info("All models loaded. Ready.")
    except Exception as e:
        logger.error(f"Startup failed: {str(e)}")
        # We don't crash, but endpoints will check for availability
    yield
    # Shutdown logic if needed
    models.clear()

app = FastAPI(title="Voice AI Agent API", lifespan=lifespan)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatPayload(BaseModel):
    text: str
    history: List[dict] = []

@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "whisper": "loaded" if "stt" in models else "missing",
        "gemini": "configured" if config.GOOGLE_API_KEY else "missing",
        "tts": "loaded" if "tts" in models else "missing",
        "timestamp": datetime.now().isoformat()
    }

@app.post("/transcribe")
async def transcribe_audio(audio: UploadFile = File(...)):
    if "stt" not in models:
        raise HTTPException(status_code=503, detail="STT model not loaded")
    
    start_time = time.time()
    try:
        # Save temporary file
        temp_path = f"voice-agent/backend/data/audio/tmp_{audio.filename}"
        os.makedirs(os.path.dirname(temp_path), exist_ok=True)
        
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(audio.file, buffer)
        
        # Transcribe
        result = models["stt"].transcribe(temp_path)
        os.remove(temp_path)
        
        duration = int((time.time() - start_time) * 1000)
        logger.info(f"Transcription finished in {duration}ms: {result}")
        
        return {"text": result, "duration_ms": duration}
    except Exception as e:
        logger.error(f"Transcription error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat")
async def chat_interaction(payload: ChatPayload):
    try:
        text = payload.text
        history = payload.history
        
        # 1. Recall relevant memories
        memory_context = ""
        if "memory" in models:
            memory_context = models["memory"].recall(text)
            
        final_user_text = text
        if memory_context:
            final_user_text = f"{memory_context}\n\nUser Question: {text}"
            
        # 2. Run LangGraph Agent
        agent_result = run_agent(final_user_text, history)
        response_text = agent_result.get("response", "")
        
        # 3. Synthesize Audio
        audio_base64 = None
        if "tts" in models and response_text:
            audio_bytes = models["tts"].synthesize(response_text)
            if audio_bytes:
                audio_base64 = base64.b64encode(audio_bytes).decode("utf-8")
        
        # 4. Save to Memory
        if "memory" in models and response_text:
            models["memory"].save_memory(text, response_text)
            
        return {
            "intent": agent_result.get("intent", "general_chat"),
            "response": response_text,
            "audio_base64": audio_base64,
            "history": agent_result.get("chat_history", history)
        }
    except Exception as e:
        logger.error(f"Chat error: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/upload-docs")
async def upload_documents(files: List[UploadFile] = File(...)):
    upload_dir = "voice-agent/backend/data/uploads"
    os.makedirs(upload_dir, exist_ok=True)
    
    file_paths = []
    try:
        for file in files:
            path = os.path.join(upload_dir, file.filename)
            with open(path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            file_paths.append(path)
            
        if "doc_qa" in models:
            load_msg = models["doc_qa"].load_documents(file_paths)
            return {"message": load_msg, "files_loaded": len(file_paths)}
        
        return {"message": "Files saved, but Doc QA tool is not available.", "files_loaded": len(file_paths)}
    except Exception as e:
        logger.error(f"Upload error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/clear-memory")
async def clear_memory():
    memory_path = "voice-agent/backend/data/memory_index"
    try:
        if os.path.exists(memory_path):
            shutil.rmtree(memory_path)
            # Re-init if needed or models will handle next call
            return {"message": "Memory cleared"}
        return {"message": "No memory index found"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to clear memory: {str(e)}")

@app.post("/speak")
async def text_to_speech(payload: dict):
    text = payload.get("text", "")
    if not text:
        raise HTTPException(status_code=400, detail="No text provided")
    
    if "tts" not in models:
        raise HTTPException(status_code=503, detail="TTS service not loaded")

    try:
        audio_bytes = models["tts"].synthesize(text)
        if not audio_bytes:
            raise HTTPException(status_code=500, detail="Failed to synthesize speech")
        
        from io import BytesIO
        audio_stream = BytesIO(audio_bytes)
        
        return StreamingResponse(
            audio_stream,
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": 'inline; filename="response.mp3"',
                "Cache-Control": "no-cache"
            }
        )
    except Exception as e:
        logger.error(f"Speak error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Global error handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception caught: {str(exc)}")
    logger.error(traceback.format_exc())
    return JSONResponse(
        status_code=500,
        content={"error": "Something went wrong", "detail": str(exc)}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
