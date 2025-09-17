from fastapi import FastAPI, Header, HTTPException
from typing import Optional
from pathlib import Path
from app.models import MemoryInput, ChatRequest
from app.services.memory_service import save_memory_to_firestore, get_recent_memories_from_firestore
from app.services.vertex_ai_service import generate_chat_response

# Load the system prompt from the file at startup.
# This is more efficient than reading the file on every request.
try:
    PROMPT_FILE_PATH = Path(__file__).parent.parent / "system_prompt.txt"
    with open(PROMPT_FILE_PATH, "r", encoding="utf-8") as f:
        SYSTEM_PROMPT = f.read()
except FileNotFoundError:
    SYSTEM_PROMPT = "Error: system_prompt.txt not found. Please ensure the file exists in the project root."


app = FastAPI(title="Naeda.ai - Backend Core")

@app.post("/save-memory", status_code=201)
async def create_memory(memory: MemoryInput):
    try:
        memory_id = await save_memory_to_firestore(memory)
        return {"status": "memory saved", "memory_id": memory_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat")
async def chat_with_memory(request: ChatRequest, x_user_id: Optional[str] = Header(None)):
    try:
        user_id = x_user_id or request.user_id

        # 1. Retrieve recent memories from Firestore
        recent_memories = await get_recent_memories_from_firestore(user_id)

        # 2. Format memories into a context string for the model
        memory_context = "# [과거의 울림 (Recent Memories)]\n"
        if recent_memories:
            for mem in reversed(recent_memories):
                summary = mem.get("summary", "")
                memory_context += f"- {summary}\n"
        else:
            memory_context += "- 아직 공유된 기억이 없습니다.\n"

        # 3. Generate chat response from Vertex AI service
        ai_reply = await generate_chat_response(
            system_prompt=SYSTEM_PROMPT,
            memory_context=memory_context,
            user_message=request.message
        )

        # 4. Return the structured response
        return {
            "reply": ai_reply,
            "retrieved_memories": recent_memories
        }
    except Exception as e:
        # Catch potential exceptions from service calls and return a 500 error.
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
def health_check():
    return {"status": "Naeda.ai Backend is alive and well."}
