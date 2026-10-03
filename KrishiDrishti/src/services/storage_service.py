"""Storage Service

Provides local persistence for user scans (Phase 6).
Handles saving metadata to JSON and images to local storage.
"""

import os
import json
import uuid
import shutil
from PIL import Image
from typing import List, Optional
from datetime import datetime

from src.models.schemas import PredictionResult, ScanRecord

# Ensure data directories exist
DATA_DIR = os.path.join("data", "scans")
IMG_DIR = os.path.join(DATA_DIR, "images")
DB_PATH = os.path.join(DATA_DIR, "history.json")

os.makedirs(IMG_DIR, exist_ok=True)

def _load_db() -> List[dict]:
    if not os.path.exists(DB_PATH):
        return []
    try:
        with open(DB_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []

def _save_db(data: List[dict]):
    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def save_scan(image: Image.Image, prediction: PredictionResult) -> str:
    """Save an image and its prediction to local history."""
    scan_id = str(uuid.uuid4())
    
    # Save image
    img_filename = f"{scan_id}.jpg"
    img_path = os.path.join(IMG_DIR, img_filename)
    
    # Convert and save as standard format
    img_converted = image.convert("RGB")
    img_converted.save(img_path, format="JPEG", quality=85)
    
    # Save record
    record = {
        "id": scan_id,
        "timestamp": prediction.timestamp or datetime.now().isoformat(),
        "image_path": img_path,
        "crop": prediction.crop,
        "label": prediction.label,
        "confidence": prediction.confidence,
        "status": prediction.status
    }
    
    db = _load_db()
    db.append(record)
    _save_db(db)
    
    return scan_id

def list_scans() -> List[ScanRecord]:
    """Retrieve all saved scans, sorted newest first."""
    db = _load_db()
    records = []
    for row in db:
        records.append(ScanRecord(**row))
    
    # Sort newest first
    records.sort(key=lambda x: x.timestamp, reverse=True)
    return records

def get_scan(scan_id: str) -> Optional[ScanRecord]:
    """Retrieve a specific scan by ID."""
    db = _load_db()
    for row in db:
        if row["id"] == scan_id:
            return ScanRecord(**row)
    return None

def compare_scans(old_scan: ScanRecord, new_scan: ScanRecord) -> dict:
    """Compare two scans for history progression.
    
    Adheres strictly to the rule: Do not claim disease progression 
    unless supported. We only report changes in predictions and confidence.
    """
    
    # Time diff in days
    try:
        t1 = datetime.fromisoformat(old_scan.timestamp)
        t2 = datetime.fromisoformat(new_scan.timestamp)
        days_diff = max(0, (t2 - t1).days)
    except Exception:
        days_diff = 0
        
    same_crop = (old_scan.crop == new_scan.crop)
    label_changed = (old_scan.label != new_scan.label)
    conf_diff = new_scan.confidence - old_scan.confidence
    
    comparison_text = []
    
    if label_changed:
        comparison_text.append(f"Prediction changed from '{old_scan.label}' to '{new_scan.label}'.")
    else:
        comparison_text.append(f"Prediction remains '{new_scan.label}'.")
        
        # Only compare confidence if it's the exact same disease
        if abs(conf_diff) > 0.05:
            direction = "increased" if conf_diff > 0 else "decreased"
            comparison_text.append(f"Model confidence {direction} by {abs(conf_diff):.1%}.")
        else:
            comparison_text.append("Model confidence is roughly unchanged.")
            
    if not same_crop:
        comparison_text.append(f"Note: Crops differ ({old_scan.crop} vs {new_scan.crop}).")
        
    return {
        "days_between": days_diff,
        "summary": " ".join(comparison_text),
        "label_changed": label_changed
    }
