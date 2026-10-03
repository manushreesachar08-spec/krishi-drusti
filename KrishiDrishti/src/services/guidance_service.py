"""Guidance Service

Retrieves verified agricultural facts and sources for diagnosed diseases.
Complies with the rule: Never generate treatment itself, only expose verified facts.
"""

import json
import os
from dataclasses import dataclass, field
from typing import List, Dict, Any

@dataclass
class GuidanceSource:
    title: str
    url: str

@dataclass
class GuidanceResult:
    disease: str
    symptoms: List[str] = field(default_factory=list)
    actions: List[str] = field(default_factory=list)
    prevention: List[str] = field(default_factory=list)
    sources: List[GuidanceSource] = field(default_factory=list)
    found: bool = False

_GUIDANCE_DATA_CACHE = None

def _load_guidance_data() -> Dict[str, Any]:
    global _GUIDANCE_DATA_CACHE
    if _GUIDANCE_DATA_CACHE is not None:
        return _GUIDANCE_DATA_CACHE

    json_path = os.path.join(os.path.dirname(__file__), "..", "data", "disease_guidance.json")
    if not os.path.exists(json_path):
        print(f"[guidance_service] Warning: {json_path} not found.")
        _GUIDANCE_DATA_CACHE = {}
        return _GUIDANCE_DATA_CACHE

    try:
        with open(json_path, "r", encoding="utf-8") as f:
            _GUIDANCE_DATA_CACHE = json.load(f)
    except Exception as e:
        print(f"[guidance_service] Error loading guidance JSON: {e}")
        _GUIDANCE_DATA_CACHE = {}

    return _GUIDANCE_DATA_CACHE

def get_guidance(label: str) -> GuidanceResult:
    """Retrieve guidance for a specific disease label."""
    data = _load_guidance_data()
    
    if label not in data:
        return GuidanceResult(disease=label, found=False)
    
    entry = data[label]
    sources = [GuidanceSource(title=s["title"], url=s["url"]) for s in entry.get("sources", [])]
    
    return GuidanceResult(
        disease=label,
        symptoms=entry.get("symptoms", []),
        actions=entry.get("actions", []),
        prevention=entry.get("prevention", []),
        sources=sources,
        found=True
    )
