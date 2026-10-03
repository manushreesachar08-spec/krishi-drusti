import os
from dotenv import load_dotenv

load_dotenv()

MODEL_PATH = os.getenv("MODEL_PATH", "models/plant_disease_model.pth")
CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.60"))
MODEL_VERSION = os.getenv("MODEL_VERSION", "1.0.0")
APP_ENV = os.getenv("APP_ENV", "development")
