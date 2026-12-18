import json
from pathlib import Path
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sqlalchemy.orm import Session
from app.database import TrainingExample, SupportIntent
from app.ml.preprocessing import normalize_text

MODEL_PATH = Path(__file__).with_name("intent_model.joblib")

def build_pipeline():
    return Pipeline([
        ("tfidf", TfidfVectorizer(analyzer="char", ngram_range=(2, 5), min_df=1, sublinear_tf=True)),
        ("classifier", LogisticRegression(max_iter=1000, class_weight="balanced")),
    ])

def train_model(db: Session) -> dict:
    rows = db.query(TrainingExample.message, SupportIntent.intent_code).join(SupportIntent).order_by(TrainingExample.id).all()
    messages, labels = [normalize_text(x) for x, _ in rows], [y for _, y in rows]
    if len(set(labels)) < 2:
        raise RuntimeError("At least two intent classes are required to train the classifier")
    x_train, x_test, y_train, y_test = train_test_split(messages, labels, test_size=0.25, random_state=42, stratify=labels)
    evaluation_model = build_pipeline().fit(x_train, y_train)
    predicted = evaluation_model.predict(x_test)
    report = classification_report(y_test, predicted, output_dict=True, zero_division=0)
    matrix = confusion_matrix(y_test, predicted, labels=sorted(set(labels))).tolist()
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(build_pipeline().fit(messages, labels), MODEL_PATH)
    return {"examples":len(rows),"intents":len(set(labels)),"test_examples":len(y_test),
            "macro_f1":report["macro avg"]["f1-score"],"weighted_f1":report["weighted avg"]["f1-score"],
            "classification_report":report,"confusion_matrix_labels":sorted(set(labels)),"confusion_matrix":matrix}

if __name__ == "__main__":
    from app.database import SessionLocal
    with SessionLocal() as session:
        print(json.dumps(train_model(session), indent=2))
