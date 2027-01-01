from pathlib import Path
import re
from threading import Lock
from typing import Optional

import onnxruntime as ort

from app.config import MODEL_ARCHITECTURE, MODEL_PATH

session: Optional[ort.InferenceSession] = None
input_name: Optional[str] = None
model_architecture: str = ""
_model_lock = Lock()


def prettify_model_name(model_name: str | Path) -> str:
    """Format a model filename into a readable architecture label."""
    stem = Path(model_name).stem
    normalized = re.sub(r"[_\-]+", " ", stem).strip()

    if not normalized:
        return "Unknown"

    normalized = re.sub(r"(?<=[a-z])(?=[A-Z0-9])|(?<=[A-Z])(?=[A-Z][a-z])", " ", normalized)
    normalized = re.sub(r"(?<=[A-Za-z])(?=\d)", " ", normalized)

    return " ".join(word.capitalize() if not word.isupper() else word for word in normalized.split())


def resolve_model_architecture(
    model_path: Path, inference_session: ort.InferenceSession
) -> str:
    """Resolve model architecture from env config, ONNX metadata, or filename."""
    if MODEL_ARCHITECTURE:
        return MODEL_ARCHITECTURE

    metadata_map = getattr(inference_session.get_modelmeta(), "custom_metadata_map", {}) or {}
    for key in ("architecture", "model_architecture", "model_name", "name"):
        value = metadata_map.get(key)
        if value:
            return value

    return prettify_model_name(model_path)


def load_model() -> tuple[ort.InferenceSession, str, str]:
    """Load the local ONNX model once and return the cached session metadata."""
    global session, input_name, model_architecture

    if session is not None and input_name is not None:
        return session, input_name, model_architecture

    with _model_lock:
        if session is not None and input_name is not None:
            return session, input_name, model_architecture

        if not MODEL_PATH.is_file():
            raise FileNotFoundError(
                f"ONNX model file not found at '{MODEL_PATH}'. "
                "Ensure 'backend/models/efficientnetb0_cornmodel.onnx' is present."
            )

        try:
            loaded_session = ort.InferenceSession(str(MODEL_PATH))
        except Exception as exc:
            raise RuntimeError(
                f"Failed to load ONNX model from '{MODEL_PATH}': {exc}"
            ) from exc

        inputs = loaded_session.get_inputs()
        if not inputs:
            raise RuntimeError(f"ONNX model at '{MODEL_PATH}' defines no input tensors.")

        loaded_input_name = inputs[0].name
        loaded_architecture = resolve_model_architecture(MODEL_PATH, loaded_session)

        session = loaded_session
        input_name = loaded_input_name
        model_architecture = loaded_architecture

        print(f"Model berhasil dimuat dari {MODEL_PATH} ({model_architecture})")

    return session, input_name, model_architecture