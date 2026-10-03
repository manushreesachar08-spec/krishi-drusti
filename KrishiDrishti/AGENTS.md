# KrishiDrishti Lite — Antigravity Project Rules

## Mission
Build and maintain the KrishiDrishti Lite hackathon MVP: a software-only AI crop-health assistant that accepts a crop/leaf image, predicts a supported disease, provides confidence-aware guidance from verified knowledge, supports English/Kannada voice interaction, and demonstrates repeated-scan progression.

## Non-negotiable scope
- Do NOT add 24-hour hardware/IoT monitoring to the MVP.
- Do NOT build autonomous pesticide spraying.
- Do NOT invent agricultural treatment, dosage, chemical, or timing advice.
- Do NOT claim PlantVillage-only accuracy proves real-world field performance.
- Do NOT claim the LLM was "trained on Kannada" unless actual fine-tuning has occurred.
- Do NOT replace a working MVP with an elaborate architecture.
- Preserve working functionality when adding features.

## Source of truth
Before making substantial changes, read:
1. docs/PROJECT_SPEC.md
2. docs/ARCHITECTURE.md
3. docs/IMPLEMENTATION_PLAN.md
4. docs/STATE.md
5. docs/DECISIONS.md
6. docs/DEMO_SCRIPT.md
7. applicable files under .agents/rules/

After substantial work:
- update docs/STATE.md
- update docs/DECISIONS.md if an architectural decision changed
- update docs/CHANGELOG.md
- update docs/IMPLEMENTATION_PLAN.md checkboxes/status where relevant

## Model switching / continuity
Never assume previous chat context exists.
The repository is the memory.
Read STATE.md first to understand what is already implemented.
Do not rewrite completed work merely because a different model is active.
Inspect existing code and tests before modifying.
Prefer small, reversible changes.
Record important decisions in DECISIONS.md.

## Development principles
- Keep the application runnable after every phase.
- Prefer simple Python modules over unnecessary frameworks.
- Keep external API calls behind service interfaces.
- Put secrets only in .env; never hard-code keys.
- Provide fallbacks when optional APIs fail.
- Use deterministic demo data only when explicitly marked as demo/fallback.
- Never silently substitute fake model predictions for real predictions.
- Every user-visible AI claim must have a clear source or be labeled as an estimate.
- Add tests for core logic.
- Avoid large refactors during the hackathon unless required to fix a blocker.

## Definition of done
A feature is not done until:
1. It works end-to-end.
2. It has a clear error/fallback path.
3. It does not break the existing demo.
4. Relevant tests pass.
5. STATE.md reflects the new state.
6. CHANGELOG.md records the change.
