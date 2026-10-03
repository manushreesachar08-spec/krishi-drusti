# Data Schema

## Scan
- scan_id: string
- timestamp: ISO datetime
- crop: string
- image_path: string
- predicted_label: string
- confidence: float
- status: ok/uncertain/unsupported/error
- model_version: string
- severity_estimate: optional string
- health_score: optional integer
- notes: optional string

## Guidance JSON
Each disease key contains:
- symptoms: list[string]
- actions: list[string]
- prevention: list[string]
- sources: list[{title, url}]

Do not store unverified treatment claims.
