# Implementation Plan

## Phase 0 — Repository
- [x] Create project structure.
- [x] Add requirements.
- [x] Add .env.example.
- [x] Add AGENTS.md/rules.
- [x] Add docs and state files.
- [x] Verify app launches.

## Phase 1 — Vision
- [x] Choose available model.
- [x] Implement model loader.
- [x] Cache model.
- [x] Implement image preprocessing.
- [x] Implement prediction schema.
- [x] Add confidence threshold.
- [x] Add demo images.
- [x] Test supported and unsupported inputs.

## Phase 2 — Diagnosis UI
- [x] Upload image.
- [x] Analyze button.
- [x] Diagnosis card.
- [x] Confidence card.
- [x] Uncertainty state.
- [x] Explanation panel.

## Phase 3 — Guidance
- [x] Create disease_guidance.json.
- [x] Add verified source URLs.
- [x] Implement retrieval.
- [x] Add action plan UI.
- [x] Add safe fallback.

## Phase 4 — Assistant
- [x] Preserve current scan context in session.
- [x] Add question input.
- [x] Add grounded prompt.
- [x] Add LLM provider adapter.
- [x] Add no-LLM fallback.

## Phase 5 — Voice
- [x] STT adapter.
- [x] English/Kannada handling.
- [x] TTS adapter.
- [x] Push-to-talk UI.
- [x] Voice fallback.

## Phase 6 — History
- [x] Save scan.
- [x] Display scan list.
- [x] Compare two or more scans.
- [x] Show supported change metrics only.

## Phase 7 — Polish
- [ ] Loading states.
- [ ] Error states.
- [ ] Empty states.
- [ ] Mobile-ish responsive layout where feasible.
- [ ] Demo data.
- [ ] Final 2-minute demo path.

## Phase 8 — Optional only if P0 is stable
- [ ] Weather.
- [ ] Severity.
- [ ] Better RAG.
- [ ] Future monitoring visualization.
