import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "efficientnetb0_cornmodel.onnx"
MODEL_ARCHITECTURE = os.getenv("MODEL_ARCHITECTURE", "").strip()

CLASS_NAMES = [
    "Blight",
    "Common Rust",
    "Gray Leaf Spot",
    "Healthy"
]

IMAGE_SIZE = (224, 224)
