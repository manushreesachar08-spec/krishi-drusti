# Internal Service Contracts

## Vision
`predict(image, crop=None) -> PredictionResult`

PredictionResult:
- crop: string | null
- label: string
- confidence: float
- top_k: list
- model_version: string
- status: "ok" | "uncertain" | "unsupported" | "error"

## Guidance
`get_guidance(label) -> GuidanceResult`

GuidanceResult:
- disease
- symptoms
- actions
- prevention
- sources
- found: bool

## Assistant
`answer(question, prediction, guidance, language) -> AssistantResponse`

AssistantResponse:
- text
- language
- sources
- grounded: bool

## Speech-to-text
`transcribe(audio) -> TranscriptResult`

- text
- language
- confidence optional

## Text-to-speech
`synthesize(text, language) -> audio`

## Storage
`save_scan(scan) -> scan_id`
`list_scans() -> list[Scan]`
`get_scan(scan_id) -> Scan`
