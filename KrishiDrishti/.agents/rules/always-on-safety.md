---
trigger: always_on
description: "Always-on safety and truthfulness rules for KrishiDrishti Lite."
---

# Agricultural AI Safety Rules

- Never fabricate disease treatment, pesticide names, chemical dosage, application interval, or legal/regulatory advice.
- Prefer retrieved/curated agricultural sources.
- If the knowledge base has no verified guidance, say that verified guidance is unavailable.
- Disease prediction is probabilistic. Never phrase a prediction as a confirmed diagnosis.
- Low-confidence or unsupported images must trigger an uncertainty state.
- Severity/health scores are communication estimates, not validated agronomic measurements.
- Do not infer disease progression from time alone. Only report changes that the implemented comparison method supports.
- Clearly distinguish model output, retrieved facts, and LLM-generated wording.
