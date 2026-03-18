from pydantic import BaseModel,Field
from typing import Optional,Dict,Any
class DocumentText(BaseModel):
    text: str
    file_name:str
    
class Chunk(BaseModel):
    chunk_id:str
    text:str
    file_name:str
    source:str
    
class Hit(BaseModel):
    id: str
    document: str
    similarity: float = Field(ge=0.0,le=1.0)
    metadata:Optional[Dict[str,Any]]
    

class LLMAnswer(BaseModel):
    cause: str
    confidence: float = Field(ge =0.0, le=1.0)
    source:str
    
class RouteDecision(BaseModel):
    intent: str
    domain: str
    tool:str
    confidence:float = Field(ge=0.0, le = 1.0)

    