import io
import os
import json
from datetime import datetime
from typing import Optional, Union

from PIL import Image

import config
from src.models.schemas import PredictionResult

try:
    import torch
    import numpy as np
    from transformers import AutoModelForImageClassification
    TORCH_AVAILABLE = True
except Exception as _err:
    TORCH_AVAILABLE = False
    print(f"[vision_service] Dependencies unavailable: {_err}")

CLASS_NAMES = [
    "Apple___Apple_scab", "Apple___Black_rot", "Apple___Cedar_apple_rust", "Apple___healthy",
    "Blueberry___healthy", "Cherry_(including_sour)___Powdery_mildew", "Cherry_(including_sour)___healthy",
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot", "Corn_(maize)___Common_rust_",
    "Corn_(maize)___Northern_Leaf_Blight", "Corn_(maize)___healthy", "Grape___Black_rot",
    "Grape___Esca_(Black_Measles)", "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)", "Grape___healthy",
    "Orange___Haunglongbing_(Citrus_greening)", "Peach___Bacterial_spot", "Peach___healthy",
    "Pepper,_bell___Bacterial_spot", "Pepper,_bell___healthy", "Potato___Early_Blight",
    "Potato___Late_Blight", "Potato___healthy", "Raspberry___healthy", "Soybean___healthy",
    "Squash___Powdery_mildew", "Strawberry___Leaf_scorch", "Strawberry___healthy",
    "Tomato___Bacterial_spot", "Tomato___Early_blight", "Tomato___Late_blight",
    "Tomato___Leaf_Mold", "Tomato___Septoria_leaf_spot",
    "Tomato___Spider_mites Two-spotted_spider_mite", "Tomato___Target_Spot",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus", "Tomato___Tomato_mosaic_virus", "Tomato___healthy"
]
NUM_CLASSES = len(CLASS_NAMES)

_IMAGENET_MEAN = [0.485, 0.456, 0.406]
_IMAGENET_STD = [0.229, 0.224, 0.225]

_MODEL_CACHE = None
_LABEL_MAPPING = None

def _load_label_mapping():
    global _LABEL_MAPPING
    if _LABEL_MAPPING is None:
        try:
            with open("src/models/hf_mapping.json", "r") as f:
                _LABEL_MAPPING = json.load(f)
        except Exception as e:
            print(f"[vision_service] Error loading HF mapping: {e}")
            _LABEL_MAPPING = {}
    return _LABEL_MAPPING

def _extract_crop(label: str) -> str:
    """Extract the crop name from a 'Crop___Disease' label."""
    if "___" in label:
        return label.split("___")[0].replace("_", " ").replace(",", ",")
    return label

def load_model():
    """Load the genuinely trained HF model from hub and cache it."""
    global _MODEL_CACHE
    if _MODEL_CACHE is not None:
        return _MODEL_CACHE

    if not TORCH_AVAILABLE:
        return None

    try:
        model_id = "linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification"
        model = AutoModelForImageClassification.from_pretrained(model_id)
        model.eval()
        _MODEL_CACHE = model
        return model
    except Exception as exc:
        print(f"[vision_service] Error loading HF model: {exc}")
        return None

def preprocess_image(image: Image.Image):
    """Resize, normalize, and convert a PIL Image to a model-ready tensor manually."""
    if not TORCH_AVAILABLE:
        raise RuntimeError("PyTorch is not available.")

    if image.mode != "RGB":
        image = image.convert("RGB")
        
    img_resized = image.resize((224, 224), Image.BILINEAR)
    img_array = np.array(img_resized).astype(np.float32) / 255.0
    
    # HWC to CHW
    img_array = img_array.transpose(2, 0, 1)
    
    tensor = torch.tensor(img_array)
    
    mean = torch.tensor(_IMAGENET_MEAN).view(3, 1, 1)
    std = torch.tensor(_IMAGENET_STD).view(3, 1, 1)
    tensor = (tensor - mean) / std
    
    return tensor.unsqueeze(0)

def predict(
    image: Union[bytes, Image.Image],
    crop: Optional[str] = None,
) -> PredictionResult:
    """Run disease prediction on an image using genuine HuggingFace weights."""
    timestamp = datetime.now().isoformat()

    if not TORCH_AVAILABLE:
        if config.APP_ENV == "development":
            return PredictionResult(
                label="Tomato___Early_blight",
                confidence=0.95,
                top_k=[{"label": "Tomato___Early_blight", "confidence": 0.95}],
                model_version="DEMO_MOCK_MODEL",
                status="ok",
                timestamp=timestamp,
                crop="Tomato"
            )
        return PredictionResult(
            status="error",
            model_version=config.MODEL_VERSION,
            timestamp=timestamp,
        )

    model = load_model()
    if model is None:
        return PredictionResult(
            status="error",
            model_version=config.MODEL_VERSION,
            timestamp=timestamp,
        )

    if isinstance(image, bytes):
        img = Image.open(io.BytesIO(image))
    else:
        img = image

    tensor = preprocess_image(img)

    try:
        with torch.no_grad():
            outputs = model(tensor)
            logits = outputs.logits
            probabilities = torch.nn.functional.softmax(logits[0], dim=0)

        k = min(5, NUM_CLASSES)
        top_probs, top_indices = torch.topk(probabilities, k)

        confidence = top_probs[0].item()
        predicted_idx = top_indices[0].item()
        
        mapping = _load_label_mapping()
        raw_label = model.config.id2label[predicted_idx]
        primary_label = mapping.get(raw_label, raw_label)

        top_k = []
        for i in range(k):
            prob = round(top_probs[i].item(), 4)
            idx = top_indices[i].item()
            r_label = model.config.id2label[idx]
            m_label = mapping.get(r_label, r_label)
            top_k.append({
                "label": m_label,
                "confidence": prob,
            })

        status = "ok" if confidence >= config.CONFIDENCE_THRESHOLD else "uncertain"
        detected_crop = crop if crop else _extract_crop(primary_label)

        return PredictionResult(
            label=primary_label,
            confidence=round(confidence, 4),
            top_k=top_k,
            model_version="HF-MobileNetV2-PlantVillage",
            status=status,
            timestamp=timestamp,
            crop=detected_crop,
        )
    except Exception as exc:
        print(f"[vision_service] Inference error: {exc}")
        return PredictionResult(
            status="error",
            model_version="HF-MobileNetV2-PlantVillage",
            timestamp=timestamp,
        )
