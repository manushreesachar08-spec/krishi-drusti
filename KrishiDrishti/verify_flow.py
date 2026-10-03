"""End-to-End Verification Flow for Phases 1-4"""
from PIL import Image
from src.services.vision_service import predict
from src.services.guidance_service import get_guidance
from src.services.assistant_service import answer

def verify():
    print("--- 1. Testing Vision Service ---")
    img = Image.new("RGB", (224, 224), color="green")
    pred = predict(img)
    print(f"Prediction Status: {pred.status}")
    print(f"Predicted Label: {pred.label}")
    print(f"Confidence: {pred.confidence}")
    print(f"Model Version: {pred.model_version}")

    print("\n--- 2. Testing Guidance Service ---")
    if pred.status in ["ok", "uncertain"]:
        guidance = get_guidance(pred.label)
        print(f"Found guidance: {guidance.found}")
        print(f"Symptoms count: {len(guidance.symptoms)}")
        print(f"Actions count: {len(guidance.actions)}")
    else:
        print("Skipping guidance due to vision error.")
        guidance = None

    print("\n--- 3. Testing Assistant Service ---")
    if guidance:
        question = "Can this spread to other plants?"
        ans = answer(question, pred, guidance)
        print(f"Response: {ans.text}")
        print(f"Grounded: {ans.grounded}")
        print(f"Sources: {ans.sources}")

if __name__ == "__main__":
    verify()
