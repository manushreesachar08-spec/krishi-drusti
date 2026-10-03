# Build Phase 1 — Vision MVP

Read the repository docs first.

Implement only Phase 1 from docs/IMPLEMENTATION_PLAN.md.

Goal:
Image upload → preprocessing → trained/pretrained crop disease model → PredictionResult → diagnosis UI.

Requirements:
- Do not build voice yet.
- Do not build RAG yet.
- Do not add unnecessary frameworks.
- Model must be loaded/cached, not trained at app startup.
- If no reliable model artifact exists, stop and explain the exact blocker rather than silently faking predictions.
- Add smoke tests.
- Update STATE.md and CHANGELOG.md.
