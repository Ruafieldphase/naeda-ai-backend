from google.cloud import firestore
from app.models import MemoryInput
from datetime import datetime

# Firestore client (GCP 인증정보 필요)
db = firestore.Client()

async def save_memory_to_firestore(memory_data: MemoryInput):
    doc_ref = db.collection("memories").document()
    doc_ref.set({
        "user_id": memory_data.user_id,
        "summary": memory_data.summary,
        "timestamp": datetime.utcnow()
    })
    return doc_ref.id

async def get_recent_memories_from_firestore(user_id: str, limit: int = 3):
    memories_ref = db.collection("memories")
    query = memories_ref.where("user_id", "==", user_id).order_by("timestamp", direction=firestore.Query.DESCENDING).limit(limit)
    docs = query.stream()
    memories = [doc.to_dict() for doc in docs]
    return memories
