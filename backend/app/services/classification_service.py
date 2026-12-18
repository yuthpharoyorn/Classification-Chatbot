import re
import joblib
from sqlalchemy.orm import Session
from app.ml.preprocessing import normalize_text
from app.ml.train import MODEL_PATH

# With 16 intents, raw Logistic Regression probabilities for clear questions
# can be close to 0.13. Keep the rejection threshold below those scores; the
# expanded training set and unknown-query check still preserve a useful fallback.
CONFIDENCE_THRESHOLD = 0.12
_pipeline = None

def detect_language(text: str, requested: str | None = None) -> str:
    if re.search(r"[\u1780-\u17ff]", text):
        return "km"
    if requested in {"en", "km"}:
        return requested
    return "en"

def classify(db: Session, message: str) -> tuple[str, float]:
    global _pipeline
    if _pipeline is None:
        if not MODEL_PATH.exists():
            raise RuntimeError("Intent model has not been trained")
        _pipeline = joblib.load(MODEL_PATH)
    probabilities = _pipeline.predict_proba([normalize_text(message)])[0]
    best = int(probabilities.argmax())
    confidence = float(probabilities[best])
    if confidence < CONFIDENCE_THRESHOLD:
        return "UNKNOWN", confidence
    return str(_pipeline.classes_[best]), confidence
