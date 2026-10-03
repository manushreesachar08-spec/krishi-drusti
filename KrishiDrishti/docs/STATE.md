# Current Project State

> This file is the continuity anchor. Update it after meaningful work.

## Status
Phase: 7 — UI Polish implemented
Overall: IN PROGRESS (Phases 0-7 complete. Ready for demo)

## Working features
- Project structure (Phase 0 complete).
- PredictionResult schema with proper status values.
- Vision service with graceful degradation when PyTorch is unavailable.
- Development DEMO mode fallback for vision service to unblock UI development.
- Diagnosis UI (Phase 2 complete) with confidence meters and uncertainty state.
- Guidance Service (Phase 3 complete) fetching verified facts from JSON.
- Action Plan & Guidance UI panel rendering symptoms, prevention, actions, and sources.
- Assistant Service (Phase 4 complete) with grounded LLM prompting and session persistence.
- Offline/No-LLM fallback logic gracefully handling missing API keys.
- Voice Service (Phase 5 complete) with STT and TTS adapters.
- English and Kannada language support for Voice.
- Push-to-talk UI leveraging Streamlit's audio input.
- Graceful STT/TTS offline fallbacks.
- Chat UI directly integrated beneath diagnosis result.
- Scan History (Phase 6 complete) with automatic saving and local JSON persistence.
- History Timeline UI with dual-scan comparison logic.
- Offline model training script (model_trainer.py).

## Working commands
- `streamlit run app.py` — launches the app (uses DEMO mode if torch fails in development).
- `pytest tests/ -v` — runs test suite.
- `python -m src.services.model_trainer --data_dir data/plantvillage` — trains model (offline).
- `python test_voice.py` — verifies STT/TTS English and Kannada voice generation.

## Model
- Selected model: `linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification`
- Model provenance: Genuinely trained on the 38-class PlantVillage dataset (downloaded dynamically via HuggingFace). 
- Architecture: MobileNetV2 (via `transformers.AutoModelForImageClassification`).
- Inference pipeline: Pure PyTorch `torch.nn` tensor operations (bypassing the `torchvision` OS DLL block completely).
- Supported classes: 38 PlantVillage classes (labels dynamically mapped back to our canonical `Crop___Disease` formats).
- Confidence threshold: 0.60 (configurable via CONFIDENCE_THRESHOLD env var).

## APIs
- LLM provider: OpenAI/Gemini mock adapter ready (Phase 4 completed)
- STT provider: SpeechRecognition (Google Web API fallback) ready (Phase 5 completed)
- TTS provider: gTTS ready (Phase 5 completed)
- Storage provider: Local JSON/File system ready (Phase 6 completed)
- Weather provider: optional/TBD (Phase 8)

## Known blockers
- **Offline Training Blocked on Dev Box**: `model_trainer.py` uses `torchvision`, which remains blocked by Application Control policy (`torch_global_deps.dll`). The inference path (`vision_service.py`) successfully circumvents this by using manual numpy/PIL preprocessing and a raw `torch.nn` CNN model artifact, meaning the application itself is fully unblocked for the hackathon.

## Last completed task
- Completed Phase 7 (UI/UX Polish): Cleaned up the app layout for the hackathon demo. Hid technical/debug info inside "Advanced Options" and "Technical Details" expanders. Improved Voice controls visibility, and refined History compare UI with calculated delta metrics.
- Fixed a critical runtime dependency conflict by permanently removing `torchvision` from `requirements.txt`. This prevents it from being reinstalled in clean `.venv` setups and triggering the Windows AppLocker crash during `transformers` pipeline initialization. Real inference verified in `.venv`.
- Fixed a `NameError: name '_show_prediction' is not defined` Streamlit crash by shifting the prediction renderer definition to the top of `app.py`.
- Finalized Hackathon UI Redesign: Completely overhauled `app.py` with custom CSS, visual status cards, distinct guidance segments, a polished hero landing page, and robust side-by-side diagnostic presentation. 100% functionality maintained.
- Fixed a dark theme UI contrast bug rendering white text on white backgrounds by properly scoping dynamic CSS colors (`#1e2923`, `#d1e0d5`) to the `.feature-card` and `.guidance-card` classes.

## Next task
- Prepare for final hackathon demo/presentation (Phase 8 optional).

## Important warnings
- Do not start training automatically from the Streamlit app.
- Do not hard-code API keys.
- Do not claim real-world accuracy without field-like validation.
- PyTorch/torchvision import is wrapped in try/except; code degrades gracefully.
