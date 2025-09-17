from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class MemoryInput(BaseModel):
    user_id: str = Field(..., description="사용자 고유 ID")
    summary: str = Field(..., description="기억 요약 내용")

class MemoryRecord(BaseModel):
    user_id: str
    summary: str
    timestamp: datetime

class ChatRequest(BaseModel):
    user_id: str
    session_id: str
    message: str
