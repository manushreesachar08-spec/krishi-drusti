---
trigger: always_on
description: "Core implementation rules for the hackathon MVP."
---

# Implementation Rules

- Keep Streamlit as the primary UI unless a concrete blocker requires a change.
- Keep the vision model behind a service function/interface.
- Keep voice/STT/TTS behind service functions/interfaces.
- Keep guidance retrieval independent from the LLM provider.
- All secrets come from environment variables.
- Every external service must have a graceful fallback.
- Do not download large datasets at app startup.
- Do not retrain models when the application starts.
- Load model artifacts once and cache them.
- Keep demo assets under assets/demo_images/.
- Use typed/configured schemas for prediction results.
