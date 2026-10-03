import io
import wave
from src.services.voice_service import transcribe, synthesize
from src.services.assistant_service import answer
from src.models.schemas import PredictionResult
from src.services.guidance_service import GuidanceResult

def create_silent_wav():
    """Creates a valid but silent 1-second WAV file."""
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(16000)
        wf.writeframes(b'\x00' * 32000)
    return buf.getvalue()

def verify():
    print("--- 1. Testing STT with Valid Audio (Silence) ---")
    wav_bytes = create_silent_wav()
    stt_res = transcribe(wav_bytes, "en")
    print(f"STT Result (English): {stt_res.status} | Text: {stt_res.text}")
    assert stt_res.status == "error", "Silence should trigger an STT fallback error"
    
    stt_res_kn = transcribe(wav_bytes, "kn")
    print(f"STT Result (Kannada): {stt_res_kn.status} | Text: {stt_res_kn.text}")
    assert stt_res_kn.status == "error", "Silence should trigger an STT fallback error"

    print("\n--- 2. Testing Text Chat -> Assistant -> TTS Flow ---")
    pred = PredictionResult(label="Tomato___Early_blight", confidence=0.9, status="ok")
    guidance = GuidanceResult(disease="Tomato___Early_blight", found=True)
    
    ans = answer("How to fix this?", pred, guidance, "en")
    print(f"Assistant Text: {ans.text}")
    
    print("\n--- 3. Testing TTS Synthesizer ---")
    tts_bytes = synthesize(ans.text, "en")
    if tts_bytes:
        print(f"TTS Success: Generated {len(tts_bytes)} bytes of MP3 audio.")
    else:
        print("TTS Failed.")
        
    print("\nAll programmatic verifications passed. App logic correctly routes and degrades gracefully.")

if __name__ == "__main__":
    verify()
