# KrishiDrishti Lite — Project Specification

## 1. Product
KrishiDrishti Lite is a software-only AI crop-health assistant for a hackathon. A farmer uploads a crop/leaf image, receives a likely disease prediction with confidence, gets concise source-grounded assistance, and can interact in English or Kannada voice. Repeated uploads demonstrate a path toward continuous monitoring without hardware.

## 2. MVP promise
**Photograph → AI prediction → confidence/risk → action guidance → Kannada/English voice → scan history**

## 3. Must-have features
- Image upload/capture.
- Supported crop selection if required.
- Disease prediction.
- Confidence display.
- Clear uncertainty state.
- Guidance from a curated agricultural knowledge base.
- Follow-up assistant questions.
- English + Kannada voice input/output.
- Save repeated scans.
- Simple scan progression view.
- Single-command documented startup.

## 4. Optional features
- Weather context.
- LLM conversational layer if not already available.
- Visible severity estimate if a defensible method exists.
- Source citations in UI.

## 5. Explicitly out of scope
- 24-hour physical monitoring.
- IoT camera hardware.
- Autonomous treatment/spraying.
- Large custom foundation model.
- Custom LLM fine-tuning.
- Production mobile app.
- Complex authentication.
- Expert marketplace.

## 6. Initial disease scope
Preferred:
Tomato: healthy, bacterial spot, early blight, late blight, leaf mold, septoria leaf spot.
Potato: healthy, early blight, late blight.
Corn: healthy, common rust, northern leaf blight.

Use the classes actually supported by the selected model if different.

## 7. User flow
1. Open dashboard.
2. Scan crop.
3. Upload image.
4. Analyze.
5. Show prediction/confidence.
6. Show action guidance.
7. Ask follow-up question.
8. Use Kannada/English voice.
9. Save scan.
10. Compare later scans.

## 8. Trust model
The app must clearly distinguish:
- Vision model prediction.
- Confidence.
- Retrieved agricultural facts.
- LLM explanation.
- Estimates such as health/severity score.

## 9. Dataset strategy
PlantVillage is the initial training/baseline dataset.
PlantDoc and/or fresh phone photographs are used for robustness testing.
Do not claim PlantVillage-only performance proves field readiness.

## 10. Success criteria
A judge can complete the core farmer journey in under 2 minutes and understand the value without reading source code.
