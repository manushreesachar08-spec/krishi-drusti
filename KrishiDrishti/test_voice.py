import os
from src.services.voice_service import synthesize, transcribe

def test_voice():
    print("Testing English TTS...")
    en_audio = synthesize("Hello, this is a test of the English text to speech system.", "en")
    if en_audio:
        print(f"Success! Generated {len(en_audio)} bytes of English MP3 audio.")
    else:
        print("Failed to generate English TTS.")
        
    print("\nTesting Kannada TTS...")
    kn_audio = synthesize("ನಮಸ್ಕಾರ, ಇದು ಕನ್ನಡದ ಪರೀಕ್ಷೆ.", "kn")
    if kn_audio:
        print(f"Success! Generated {len(kn_audio)} bytes of Kannada MP3 audio.")
    else:
        print("Failed to generate Kannada TTS.")
        
    print("\nTesting STT with empty audio bytes (should fail gracefully)...")
    # This will raise a wave parsing error inside sr.AudioFile, which gets caught
    stt_res = transcribe(b"dummy_bytes", "en")
    print(f"STT Result: Status={stt_res.status}, Text={stt_res.text}")

if __name__ == "__main__":
    test_voice()
