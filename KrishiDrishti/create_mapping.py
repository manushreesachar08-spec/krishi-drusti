import json

HF_LABELS = {
  "0": "Apple Scab", "1": "Apple with Black Rot", "2": "Cedar Apple Rust", "3": "Healthy Apple",
  "4": "Healthy Blueberry Plant", "5": "Cherry with Powdery Mildew", "6": "Healthy Cherry Plant",
  "7": "Corn (Maize) with Cercospora and Gray Leaf Spot", "8": "Corn (Maize) with Common Rust",
  "9": "Corn (Maize) with Northern Leaf Blight", "10": "Healthy Corn (Maize) Plant",
  "11": "Grape with Black Rot", "12": "Grape with Esca (Black Measles)", "13": "Grape with Isariopsis Leaf Spot",
  "14": "Healthy Grape Plant", "15": "Orange with Citrus Greening", "16": "Peach with Bacterial Spot",
  "17": "Healthy Peach Plant", "18": "Bell Pepper with Bacterial Spot", "19": "Healthy Bell Pepper Plant",
  "20": "Potato with Early Blight", "21": "Potato with Late Blight", "22": "Healthy Potato Plant",
  "23": "Healthy Raspberry Plant", "24": "Healthy Soybean Plant", "25": "Squash with Powdery Mildew",
  "26": "Strawberry with Leaf Scorch", "27": "Healthy Strawberry Plant", "28": "Tomato with Bacterial Spot",
  "29": "Tomato with Early Blight", "30": "Tomato with Late Blight", "31": "Tomato with Leaf Mold",
  "32": "Tomato with Septoria Leaf Spot", "33": "Tomato with Spider Mites or Two-spotted Spider Mite",
  "34": "Tomato with Target Spot", "35": "Tomato Yellow Leaf Curl Virus", "36": "Tomato Mosaic Virus",
  "37": "Healthy Tomato Plant"
}

OUR_LABELS = [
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

mapping = {}
for str_id, hf_lbl in HF_LABELS.items():
    idx = int(str_id)
    mapping[hf_lbl] = OUR_LABELS[idx]
    
print("Mapping length:", len(mapping))
print("Example mapping:", list(mapping.items())[:3])

# Save it to a file so we can import it in vision_service
with open("src/models/hf_mapping.json", "w") as f:
    json.dump(mapping, f, indent=2)
