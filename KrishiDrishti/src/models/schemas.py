"""Prediction result schemas for the KrishiDrishti vision pipeline."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Any, Optional


@dataclass
class PredictionResult:
    """Structured result from the vision service.

    Status values (per API_CONTRACTS.md):
      - "ok": confident prediction
      - "uncertain": prediction below confidence threshold
      - "unsupported": image not recognized as a supported crop/disease
      - "error": model loading or inference failure
    """

    label: str = ""
    confidence: float = 0.0
    top_k: List[Dict[str, Any]] = field(default_factory=list)
    model_version: str = ""
    status: str = "ok"  # ok | uncertain | unsupported | error
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    crop: Optional[str] = None
@dataclass
class TranscriptResult:
    """Structured result from the STT service."""
    text: str = ""
    language: str = "en"
    confidence: Optional[float] = None
    status: str = "ok"  # ok | error

@dataclass
class ScanRecord:
    """Represents a saved scan in the history timeline."""
    id: str
    timestamp: str
    image_path: str
    crop: Optional[str]
    label: str
    confidence: float
    status: str
