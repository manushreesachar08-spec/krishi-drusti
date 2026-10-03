# Test Plan

## Smoke tests
- App starts from documented command.
- Image upload works.
- Prediction returns.
- Diagnosis renders.
- Guidance renders.
- Voice fallback works.
- Scan can be saved.
- History loads.

## Negative tests
1. Random non-leaf image.
2. Unsupported crop.
3. Corrupt image.
4. Very low-confidence prediction.
5. Missing model artifact.
6. Missing LLM key.
7. STT failure.
8. TTS failure.
9. Missing guidance entry.
10. Empty history.

## Trust tests
- Low confidence is not shown as certain.
- LLM cannot invent a dosage when guidance is absent.
- Source links are preserved.
- Health/severity estimates are labeled as estimates.

## Demo test
Run the exact flow in docs/DEMO_SCRIPT.md twice from a clean start.
