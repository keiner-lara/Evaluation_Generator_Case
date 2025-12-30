from typing import Optional, Dict, Any
from sqlmodel import SQLModel, Field, JSON
from datetime import datetime, timezone

class EvaluationCaseBase(SQLModel):
    title: str = Field(index=True)
    description: Optional[str] = None
    difficulty: str
    content: Dict[str, Any] = Field(default_factory=dict, sa_type=JSON)

class EvaluationCase(EvaluationCaseBase, table=True):
    __tablename__ = "evaluation_cases"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class EvaluationCaseCreate(EvaluationCaseBase):
    pass

class PromptRequest(SQLModel):
    topic: str
    difficulty: str = "Medium"