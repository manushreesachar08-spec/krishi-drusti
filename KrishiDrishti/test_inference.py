import os
from PIL import Image
from src.services.vision_service import predict

def run_test(img, name):
    print(f"\n--- Testing {name} ---")
    result = predict(img)
    print(f"Status: {result.status}")
    print(f"Model Version: {result.model_version}")
    print(f"Prediction: {result.label} ({result.confidence:.2%})")
    print("Top-K:")
    for k in result.top_k:
        print(f"  - {k['label']}: {k['confidence']:.2%}")

def test_real_inference():
    print("Loading HuggingFace MobileNetV2 Pipeline (First time might download)...")
    
    # 1. Test with a solid color image
    img_color = Image.new("RGB", (300, 300), color="green")
    run_test(img_color, "Solid Green Image")
    
    # 2. Test with real downloaded leaf
    if os.path.exists("sample_leaf.jpg"):
        img_leaf = Image.open("sample_leaf.jpg")
        run_test(img_leaf, "Real Leaf Image")
    else:
        print("Real leaf image not found!")

if __name__ == "__main__":
    test_real_inference()
