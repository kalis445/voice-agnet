import os
import re
import logging
from google.cloud import texttospeech
from .. import config

logger = logging.getLogger(__name__)

class GoogleTTS:
    def __init__(self):
        try:
            # The client will use GOOGLE_APPLICATION_CREDENTIALS env var automatically
            self.client = texttospeech.TextToSpeechClient()
            logger.info("GoogleTTS initialized.")
        except Exception as e:
            logger.error(f"Failed to initialize GoogleTTS: {str(e)}")
            self.client = None

    def clean_text(self, text: str) -> str:
        """
        Removes markdown, URLs, and extra whitespace for clean speech.
        """
        # Remove markdown symbols
        text = re.sub(r'[*#_~`>]', '', text)
        # Remove URLs
        text = re.sub(r'https?://\S+|www\.\S+', '', text)
        # Replace newlines with spaces
        text = text.replace('\n', ' ')
        # Remove multiple spaces
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    def synthesize(self, text: str, output_path: str = None) -> bytes:
        """
        Synthesizes text to MP3 bytes and optionally saves to file.
        """
        if not self.client:
            logger.error("TTS client not initialized.")
            return b""

        cleaned_text = self.clean_text(text)
        if not cleaned_text:
            return b""

        try:
            input_text = texttospeech.SynthesisInput(text=cleaned_text)
            
            # Using en-US-Neural2-F for high quality
            voice = texttospeech.VoiceSelectionParams(
                language_code="en-US",
                name="en-US-Neural2-F",
                ssml_gender=texttospeech.SsmlVoiceGender.FEMALE
            )
            
            audio_config = texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.MP3,
                speaking_rate=1.0,
                pitch=0.0
            )

            logger.info(f"Synthesizing text: {cleaned_text[:50]}...")
            response = self.client.synthesize_speech(
                request={"input": input_text, "voice": voice, "audio_config": audio_config}
            )

            if output_path:
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                with open(output_path, "wb") as out:
                    out.write(response.audio_content)
                logger.info(f"Audio saved to {output_path}")

            return response.audio_content
        except Exception as e:
            logger.error(f"TTS synthesis failed: {str(e)}")
            return b""

    def synthesize_to_file(self, text: str, filename: str) -> str:
        """
        Helper to save audio to the backend/data/audio directory.
        """
        audio_dir = "voice-agent/backend/data/audio"
        os.makedirs(audio_dir, exist_ok=True)
        path = os.path.join(audio_dir, f"{filename}.mp3")
        
        result_bytes = self.synthesize(text, output_path=path)
        return path if result_bytes else ""

if __name__ == "__main__":
    # Test case
    tts = GoogleTTS()
    audio = tts.synthesize("Hello! I am your voice assistant. How can I help you today?")
    if audio:
        test_path = "voice-agent/backend/data/audio/test_output.mp3"
        os.makedirs(os.path.dirname(test_path), exist_ok=True)
        with open(test_path, "wb") as f:
            f.write(audio)
        print(f"Success! Audio saved to {test_path}")
        print(f"Audio size: {len(audio)} bytes")
    else:
        print("TTS failed — check your credentials")
