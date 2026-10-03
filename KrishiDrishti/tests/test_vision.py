"""Tests for the vision pipeline (Phase 1).

Run with:
    pytest tests/test_vision.py -v

Tests that require PyTorch are automatically skipped if torch is blocked
or unavailable (e.g. Windows Application Control policy).
"""

import io
import pytest
from PIL import Image

from src.models.schemas import PredictionResult
from src.services.vision_service import (
    CLASS_NAMES,
    NUM_CLASSES,
    TORCH_AVAILABLE,
    _extract_crop,
)
import config

# Conditional imports — only when torch is actually loadable.
if TORCH_AVAILABLE:
    import torch
    from src.services.vision_service import preprocess_image, predict

needs_torch = pytest.mark.skipif(
    not TORCH_AVAILABLE,
    reason="PyTorch is not available (blocked by system policy or not installed)",
)


# ── Schema tests (no torch needed) ─────────────────────────────────────

class TestPredictionResult:
    """Tests for the PredictionResult dataclass."""

    def test_default_values(self):
        result = PredictionResult()
        assert result.label == ""
        assert result.confidence == 0.0
        assert result.top_k == []
        assert result.status == "ok"
        assert result.crop is None
        assert result.timestamp != ""  # auto-populated

    def test_custom_values(self):
        result = PredictionResult(
            label="Tomato___Early_blight",
            confidence=0.92,
            status="ok",
            crop="Tomato",
            model_version="1.0.0",
        )
        assert result.label == "Tomato___Early_blight"
        assert result.confidence == 0.92
        assert result.status == "ok"
        assert result.crop == "Tomato"
        assert result.model_version == "1.0.0"

    def test_valid_status_values(self):
        """Status must be one of ok/uncertain/unsupported/error."""
        for status in ("ok", "uncertain", "unsupported", "error"):
            r = PredictionResult(status=status)
            assert r.status == status

    def test_independent_top_k_lists(self):
        """Each instance should have its own top_k list (no shared mutable default)."""
        r1 = PredictionResult()
        r2 = PredictionResult()
        r1.top_k.append({"label": "test", "confidence": 0.5})
        assert len(r2.top_k) == 0  # r2 should be unaffected


# ── Class names tests (no torch needed) ─────────────────────────────────

class TestClassNames:
    """Tests for the class name mapping."""

    def test_count(self):
        assert NUM_CLASSES == 38
        assert len(CLASS_NAMES) == 38

    def test_no_duplicates(self):
        assert len(set(CLASS_NAMES)) == len(CLASS_NAMES)

    def test_expected_classes_present(self):
        """Spot-check key classes from the project spec."""
        expected = [
            "Tomato___healthy",
            "Tomato___Early_blight",
            "Tomato___Late_blight",
            "Potato___Early_Blight",
            "Potato___Late_Blight",
            "Corn_(maize)___Common_rust_",
            "Corn_(maize)___Northern_Leaf_Blight",
        ]
        for cls in expected:
            assert cls in CLASS_NAMES, f"{cls} missing from CLASS_NAMES"


# ── Crop extraction tests (no torch needed) ─────────────────────────────

class TestCropExtraction:
    """Tests for _extract_crop helper."""

    def test_standard_label(self):
        assert _extract_crop("Tomato___Early_blight") == "Tomato"

    def test_label_with_parens(self):
        assert "Cherry" in _extract_crop("Cherry_(including_sour)___healthy")

    def test_label_with_comma(self):
        assert "Pepper" in _extract_crop("Pepper,_bell___Bacterial_spot")

    def test_no_separator(self):
        assert _extract_crop("Unknown") == "Unknown"


# ── Preprocessing tests (need torch) ───────────────────────────────────

class TestPreprocessing:
    """Tests for image preprocessing."""

    @needs_torch
    def test_output_shape(self):
        img = Image.new("RGB", (300, 400), color="red")
        tensor = preprocess_image(img)
        assert tensor.shape == (1, 3, 224, 224)
        assert isinstance(tensor, torch.Tensor)

    @needs_torch
    def test_grayscale_conversion(self):
        """Grayscale images should be converted to RGB automatically."""
        img = Image.new("L", (100, 100), color=128)
        tensor = preprocess_image(img)
        assert tensor.shape == (1, 3, 224, 224)

    @needs_torch
    def test_rgba_conversion(self):
        """RGBA images should be converted to RGB automatically."""
        img = Image.new("RGBA", (100, 100), color=(255, 0, 0, 128))
        tensor = preprocess_image(img)
        assert tensor.shape == (1, 3, 224, 224)

    @needs_torch
    def test_small_image(self):
        """Very small images should be upscaled correctly."""
        img = Image.new("RGB", (10, 10), color="green")
        tensor = preprocess_image(img)
        assert tensor.shape == (1, 3, 224, 224)


# ── Prediction tests (need torch) ──────────────────────────────────────

class TestPredict:
    """Tests for the predict function."""

    @needs_torch
    def test_missing_model_returns_error(self, monkeypatch):
        import src.services.vision_service as vs

        monkeypatch.setattr(vs, "load_model", lambda: None)
        vs._MODEL_CACHE = None

        img = Image.new("RGB", (100, 100), color="green")
        result = vs.predict(img)

        assert result.status == "error"
        assert result.label == ""
        assert result.confidence == 0.0

    @needs_torch
    def test_high_confidence_returns_ok(self, monkeypatch):
        import src.services.vision_service as vs

        class MockOutput:
            def __init__(self, logits):
                self.logits = logits
                
        class MockConfig:
            def __init__(self):
                self.id2label = {i: CLASS_NAMES[i] for i in range(38)}

        class HighConfModel:
            def __init__(self):
                self.config = MockConfig()
            def __call__(self, x):
                logits = torch.zeros(1, 38)
                logits[0, 0] = 20.0
                return MockOutput(logits)

        monkeypatch.setattr(vs, "load_model", lambda: HighConfModel())
        monkeypatch.setattr(config, "CONFIDENCE_THRESHOLD", 0.60)

        img = Image.new("RGB", (100, 100), color="green")
        result = vs.predict(img)

        assert result.status == "ok"
        assert result.label == CLASS_NAMES[0]
        assert result.confidence > 0.99

    @needs_torch
    def test_low_confidence_returns_uncertain(self, monkeypatch):
        import src.services.vision_service as vs

        class MockOutput:
            def __init__(self, logits):
                self.logits = logits
                
        class MockConfig:
            def __init__(self):
                self.id2label = {i: CLASS_NAMES[i] for i in range(38)}

        class UniformModel:
            def __init__(self):
                self.config = MockConfig()
            def __call__(self, x):
                return MockOutput(torch.ones(1, 38))

        monkeypatch.setattr(vs, "load_model", lambda: UniformModel())
        monkeypatch.setattr(config, "CONFIDENCE_THRESHOLD", 0.60)

        img = Image.new("RGB", (100, 100), color="green")
        result = vs.predict(img)

        assert result.status == "uncertain"
        assert result.confidence < 0.10

    @needs_torch
    def test_top_k_populated(self, monkeypatch):
        import src.services.vision_service as vs

        class MockOutput:
            def __init__(self, logits):
                self.logits = logits
                
        class MockConfig:
            def __init__(self):
                self.id2label = {i: CLASS_NAMES[i] for i in range(38)}

        class SimpleModel:
            def __init__(self):
                self.config = MockConfig()
            def __call__(self, x):
                return MockOutput(torch.randn(1, 38))

        monkeypatch.setattr(vs, "load_model", lambda: SimpleModel())

        img = Image.new("RGB", (100, 100), color="green")
        result = vs.predict(img)

        assert len(result.top_k) == 5
        for entry in result.top_k:
            assert "label" in entry
            assert "confidence" in entry

    @needs_torch
    def test_crop_passed_through(self, monkeypatch):
        import src.services.vision_service as vs

        class MockOutput:
            def __init__(self, logits):
                self.logits = logits
                
        class MockConfig:
            def __init__(self):
                self.id2label = {i: CLASS_NAMES[i] for i in range(38)}

        class SimpleModel:
            def __init__(self):
                self.config = MockConfig()
            def __call__(self, x):
                logits = torch.zeros(1, 38)
                logits[0, 3] = 10.0
                return MockOutput(logits)

        monkeypatch.setattr(vs, "load_model", lambda: SimpleModel())

        img = Image.new("RGB", (100, 100), color="green")
        result = vs.predict(img, crop="Apple")

        assert result.crop == "Apple"

    @needs_torch
    def test_crop_auto_detected(self, monkeypatch):
        import src.services.vision_service as vs

        class MockOutput:
            def __init__(self, logits):
                self.logits = logits
                
        class MockConfig:
            def __init__(self):
                self.id2label = {i: CLASS_NAMES[i] for i in range(38)}

        class SimpleModel:
            def __init__(self):
                self.config = MockConfig()
            def __call__(self, x):
                logits = torch.zeros(1, 38)
                logits[0, 29] = 10.0
                return MockOutput(logits)

        monkeypatch.setattr(vs, "load_model", lambda: SimpleModel())

        img = Image.new("RGB", (100, 100), color="green")
        result = vs.predict(img)

        assert result.crop == "Tomato"

    @needs_torch
    def test_bytes_input(self, monkeypatch):
        import src.services.vision_service as vs

        class MockOutput:
            def __init__(self, logits):
                self.logits = logits
                
        class MockConfig:
            def __init__(self):
                self.id2label = {i: CLASS_NAMES[i] for i in range(38)}

        class SimpleModel:
            def __init__(self):
                self.config = MockConfig()
            def __call__(self, x):
                return MockOutput(torch.zeros(1, 38))

        monkeypatch.setattr(vs, "load_model", lambda: SimpleModel())

        img = Image.new("RGB", (100, 100), color="blue")
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        img_bytes = buf.getvalue()

        result = vs.predict(img_bytes)
        assert result.status in ("ok", "uncertain")

    @needs_torch
    def test_timestamp_populated(self, monkeypatch):
        import src.services.vision_service as vs

        class MockOutput:
            def __init__(self, logits):
                self.logits = logits
                
        class MockConfig:
            def __init__(self):
                self.id2label = {i: CLASS_NAMES[i] for i in range(38)}

        class SimpleModel:
            def __init__(self):
                self.config = MockConfig()
            def __call__(self, x):
                return MockOutput(torch.zeros(1, 38))

        monkeypatch.setattr(vs, "load_model", lambda: SimpleModel())

        img = Image.new("RGB", (100, 100), color="red")
        result = vs.predict(img)

        assert result.timestamp != ""
        assert "T" in result.timestamp  # ISO format contains T


# ── Predict fallback when torch unavailable ─────────────────────────────

class TestPredictNoTorch:
    """Tests for predict() behavior when torch is unavailable."""

    def test_predict_without_torch_production_returns_error(self, monkeypatch):
        """When TORCH_AVAILABLE is False and APP_ENV is production, predict must return error."""
        import src.services.vision_service as vs

        monkeypatch.setattr(vs, "TORCH_AVAILABLE", False)
        monkeypatch.setattr(config, "APP_ENV", "production")

        img = Image.new("RGB", (100, 100), color="red")
        result = vs.predict(img)

        assert result.status == "error"

        # Restore
        monkeypatch.setattr(vs, "TORCH_AVAILABLE", TORCH_AVAILABLE)
        
    def test_predict_without_torch_development_returns_demo(self, monkeypatch):
        """When TORCH_AVAILABLE is False and APP_ENV is development, predict must return demo mock."""
        import src.services.vision_service as vs

        monkeypatch.setattr(vs, "TORCH_AVAILABLE", False)
        monkeypatch.setattr(config, "APP_ENV", "development")

        img = Image.new("RGB", (100, 100), color="red")
        result = vs.predict(img)

        assert result.status == "ok"
        assert result.model_version == "DEMO_MOCK_MODEL"
        assert result.label == "Tomato___Early_blight"

        # Restore
        monkeypatch.setattr(vs, "TORCH_AVAILABLE", TORCH_AVAILABLE)
