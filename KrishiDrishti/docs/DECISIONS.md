# Architecture Decision Record

## ADR-001 — Software-only MVP
Decision: No hardware or 24-hour monitoring in the hackathon MVP.
Reason: Deadline and reliability. The intelligence pipeline can later accept periodic camera images.

## ADR-002 — Streamlit first
Decision: Use Streamlit as the primary UI.
Reason: Fastest reliable prototype path for a Python AI project.

## ADR-003 — PlantVillage baseline, field-like validation
Decision: PlantVillage for initial training/baseline; PlantDoc/new phone images for robustness.
Reason: Controlled datasets are useful for learning but insufficient as the only evidence of field performance.

## ADR-004 — Curated agricultural knowledge
Decision: Keep guidance in a verified knowledge layer and optionally use an LLM only for explanation.
Reason: Prevent hallucinated treatment instructions.

## ADR-005 — Confidence-aware UX
Decision: Low confidence must produce uncertainty, not a forced diagnosis.
Reason: Trust and safety.

## ADR-006 — Repository is source of truth
Decision: All major decisions/state live in versioned Markdown files.
Reason: Model switching must not erase project context.

## ADR-007 — Bypassing Torchvision with HuggingFace Transformers
Decision: Uninstall `torchvision` entirely to bypass the Windows OS DLL block. Discard local raw mock models and instead dynamically load a genuinely trained `MobileNetV2` from HuggingFace (`linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification`) via the `transformers` library, utilizing manual `PIL`+`numpy` tensor preprocessing.
Reason: We required a genuinely trained crop-disease model with real learned weights for the hackathon MVP, but `torchvision.models` continually crashed the environment. By uninstalling `torchvision` and pivoting to `transformers`, we obtain a verified checkpoint trained on the PlantVillage dataset without sacrificing the local PyTorch inference path or hallucinating predictions.
