import whisper
import os
import time
import logging
import tempfile
from typing import Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load model once at module level
logger.info("Loading Whisper 'base' model...")
_model = whisper.load_model("base")
logger.info("Whisper model loaded successfully.")

class WhisperSTT:
    def __init__(self):
        self.model = _model

    def transcribe(self, audio_path: str) -> str:
        """
        Transcribes the audio file at the given path.
        """
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        start_time = time.time()
        try:
            logger.info(f"Starting transcription for: {audio_path}")
            result = self.model.transcribe(audio_path)
            text = result.get("text", "").strip()
            
            duration = time.time() - start_time
            logger.info(f"Transcription complete in {duration:.2f}s: {text[:50]}...")
            
            return text
        except Exception as e:
            logger.error(f"Transcription failed: {str(e)}")
            raise RuntimeError(f"Whisper transcription error: {str(e)}")
        finally:
            # Cleanup is typically handled by the caller who manages the temp file,
            # but we ensure we don't hold references to the file here.
            pass
