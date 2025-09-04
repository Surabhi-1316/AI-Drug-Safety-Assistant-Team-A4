from pydantic import BaseModel
from typing import List

class ChatRequest(BaseModel):
    user_message: str
    context_drugs: List[str] = []

class ChatResponse(BaseModel):
    assistant_message: str

class DrugInteraction(BaseModel):
    drug1: str
    drug2: str
    severity: str
    mechanism: str
    action: str
