from pydantic import BaseModel, Field
from typing import Optional, List

class SourceNode(BaseModel):
    title: str
    path: str
    node_id: Optional[str] = "N/A"

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: Optional[str] = None
    language: Optional[str] = None

class ChatResponse(BaseModel):
    answer: str
    detected_language: str
    sources: List[SourceNode] = []
    confidence: float = 0.0
    session_id: Optional[str] = None