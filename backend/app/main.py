import json
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import Base, engine, SessionLocal, SupportIntent, TrainingExample, SupportKnowledge
from app.routers import chat, feedback, knowledge, tickets, support_requests
from app.ml.train import train_model

app = FastAPI(title="Internal Support Chatbot", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000","http://127.0.0.1:3000"],
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(chat.router)
app.include_router(feedback.router)
app.include_router(knowledge.router)
app.include_router(tickets.router)
app.include_router(support_requests.router)

def initialize_database():
    Base.metadata.create_all(bind=engine)
    seed_path = Path(__file__).parent / "data" / "seed.json"
    seeds = json.loads(seed_path.read_text(encoding="utf-8"))
    khmer_path = Path(__file__).parent / "data" / "khmer_training.json"
    khmer_examples = json.loads(khmer_path.read_text(encoding="utf-8"))
    with SessionLocal() as db:
        for item in seeds:
            intent = db.query(SupportIntent).filter_by(intent_code=item["code"]).first()
            if intent is None:
                intent = SupportIntent(intent_code=item["code"], description=item["description"])
                db.add(intent); db.flush()
            for language in ("en", "km"):
                answer = db.query(SupportKnowledge).filter_by(intent_id=intent.id, language=language).first()
                if answer is None:
                    db.add(SupportKnowledge(intent_id=intent.id, language=language,
                        answer=item[language], category=item["category"]))
            existing = {x.message for x in db.query(TrainingExample).filter_by(intent_id=intent.id).all()}
            for sample in [*item["examples"], *khmer_examples.get(item["code"], [])]:
                if sample not in existing:
                    language = "km" if any("\u1780" <= ch <= "\u17ff" for ch in sample) else "en"
                    db.add(TrainingExample(message=sample, intent_id=intent.id, language=language))
        db.commit()
        evaluation = train_model(db)
        print("Intent model evaluation:", json.dumps({key: evaluation[key] for key in ("examples", "intents", "test_examples", "macro_f1", "weighted_f1")}, indent=2))

@app.on_event("startup")
def startup():
    initialize_database()

@app.get("/api/health")
def health():
    return {"status":"ok"}
