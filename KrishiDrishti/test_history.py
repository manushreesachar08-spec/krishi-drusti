from PIL import Image
from src.services.storage_service import save_scan, list_scans, compare_scans
from src.models.schemas import PredictionResult

def test_history():
    print("Testing Storage Service...")
    # Create mock image
    img = Image.new("RGB", (100, 100), color="blue")
    
    # Save scan 1
    p1 = PredictionResult(label="Tomato___Early_blight", confidence=0.80, status="ok", timestamp="2026-10-01T10:00:00")
    id1 = save_scan(img, p1)
    
    # Save scan 2 (confidence increased)
    p2 = PredictionResult(label="Tomato___Early_blight", confidence=0.90, status="ok", timestamp="2026-10-03T10:00:00")
    id2 = save_scan(img, p2)
    
    scans = list_scans()
    print(f"Total saved scans: {len(scans)}")
    
    scan1 = next(s for s in scans if s.id == id1)
    scan2 = next(s for s in scans if s.id == id2)
    
    comp = compare_scans(scan1, scan2)
    print("Comparison Result:", comp["summary"])
    
    # Check rule adherence (no "progression" claims, only confidence changes)
    assert "increased" in comp["summary"]
    assert "Prediction remains" in comp["summary"]
    print("History test passed.")

if __name__ == "__main__":
    test_history()
