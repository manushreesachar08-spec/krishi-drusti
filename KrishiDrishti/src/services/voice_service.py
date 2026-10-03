"""Voice Service

Provides Speech-to-Text (STT) and Text-to-Speech (TTS) capabilities.
Implements English and Kannada support using local/free adapters with graceful fallback.
"""

import io
import speech_recognition as sr
from gtts import gTTS
from typing import Optional, Union

from src.models.schemas import TranscriptResult

def transcribe(audio_bytes: bytes, language_code: str = "en") -> TranscriptResult:
    """Convert audio bytes to text using SpeechRecognition (Google Web Speech API).
    
    Args:
        audio_bytes: WAV audio data bytes.
        language_code: 'en' for English, 'kn' for Kannada.
    """
    recognizer = sr.Recognizer()
    
    try:
        # Streamlit's st.audio_input provides a WAV byte stream
        audio_file = io.BytesIO(audio_bytes)
        with sr.AudioFile(audio_file) as source:
            audio_data = recognizer.record(source)
            
        # Map our simple 'en'/'kn' codes to Google's BCP-47 codes
        bcp47_lang = "kn-IN" if language_code.startswith("kn") else "en-US"
        
        text = recognizer.recognize_google(audio_data, language=bcp47_lang)
        
        return TranscriptResult(
            text=text,
            language=language_code,
            status="ok"
        )
    except sr.UnknownValueError:
        print("[voice_service] STT: Could not understand audio")
        return TranscriptResult(
            text="[Could not understand audio. Please try speaking clearly or use text input.]",
            language=language_code,
            status="error"
        )
    except sr.RequestError as e:
        print(f"[voice_service] STT API Error: {e}")
        return TranscriptResult(
            text="[Voice recognition service is currently offline. Please use text input.]",
            language=language_code,
            status="error"
        )
    except Exception as e:
        print(f"[voice_service] STT Error: {e}")
        return TranscriptResult(
            text="[Error processing audio file.]",
            language=language_code,
            status="error"
        )

def synthesize(text: str, language_code: str = "en") -> Optional[bytes]:
    """Convert text to speech audio bytes using gTTS.
    
    Args:
        text: Text to synthesize.
        language_code: 'en' for English, 'kn' for Kannada.
        
    Returns:
        MP3 audio bytes, or None if synthesis fails.
    """
    # Clean up text for speech (e.g., remove Markdown bold/italic chars)
    clean_text = text.replace("*", "").replace("#", "")
    
    try:
        tts = gTTS(text=clean_text, lang=language_code, slow=False)
        fp = io.BytesIO()
        tts.write_to_fp(fp)
        fp.seek(0)
        return fp.read()
    except Exception as e:
        print(f"[voice_service] TTS Error: {e}")
        return None
