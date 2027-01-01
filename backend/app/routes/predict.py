from PIL import Image
import numpy as np
import io
from tensorflow.keras.applications.efficientnet import preprocess_input
from app.config import CLASS_NAMES, IMAGE_SIZE
import app.services.loadModel as model_loader


# Function untuk memproses gambar sebelum prediksi
def preprocess_image(image_bytes: bytes) -> np.ndarray:
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img = img.resize(IMAGE_SIZE)

    img = np.array(img).astype(np.float32)

    # preprocess_input untuk EfficientNetB0
    img = preprocess_input(img)

    img = np.expand_dims(img, axis=0)

    return img


# Function untuk melakukan prediksi pada gambar yang diunggah
def predict_image(image_bytes: bytes) -> dict[str, str | float]:
    img_array = preprocess_image(image_bytes)
    session, input_name, _ = model_loader.load_model()

    pred = session.run(
        None,
        {input_name: img_array}
    )[0]

    idx = int(np.argmax(pred))
    confidence = float(np.max(pred) * 100)

    return {
        "prediction": CLASS_NAMES[idx],
        "confidence": round(confidence, 2),
    }