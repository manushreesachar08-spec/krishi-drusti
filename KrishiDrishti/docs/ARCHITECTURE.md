# Architecture

## Logical flow

Farmer
→ Streamlit UI
→ Vision Service
→ Prediction Result
→ Guidance Retrieval
→ Assistant
→ Text or Voice Response
→ Scan Storage
→ History/Progression

## Components

### UI
Streamlit pages/components:
- Home
- Scan
- Diagnosis
- Assistant
- History
- Future Monitoring

### Vision Service
Responsibilities:
- validate image
- preprocess
- load cached model
- predict
- return structured PredictionResult

### Guidance Service
Responsibilities:
- load disease_guidance.json
- retrieve disease entry
- expose verified facts and sources
- never generate treatment itself

### Assistant Service
Inputs:
- current prediction
- confidence
- retrieved guidance
- user question
- language

Output:
- grounded response
- optional source list

### Voice Service
STT:
audio → text + detected language

TTS:
response text + language → audio

### Storage
For MVP SQLite or local JSON is sufficient.
Store:
scan_id, timestamp, crop, image reference, prediction, confidence, optional severity estimate.

## Failure isolation
- Model unavailable → clear model-unavailable screen.
- Voice unavailable → text input/output fallback.
- LLM unavailable → show retrieved guidance directly.
- Knowledge missing → no treatment claim.
- Unsupported image → uncertainty/unsupported state.

## Future IoT
Camera
→ scheduled image
→ same Vision Service
→ storage
→ progression/alert layer

No hardware is part of MVP.
