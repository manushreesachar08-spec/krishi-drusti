# Build Phase 3 — Voice

Read current STATE.md.

Implement English + Kannada voice interaction around the existing diagnosis context:
speech → text → grounded assistant → speech.

Keep STT/TTS behind service interfaces.
Add text fallback if voice APIs fail.
Do not modify the vision pipeline unnecessarily.
Test one English and one Kannada interaction.
Update STATE.md and CHANGELOG.md.
