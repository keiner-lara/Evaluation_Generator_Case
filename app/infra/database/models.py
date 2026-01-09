from typing import Optional, Dict, Any
from sqlmodel import SQLModel, Field, JSON, Column
from pgvector.sqlalchemy import Vector # Necesitarás instalar 'pgvector' en python
from datetime import datetime

# Esta es la tabla que ya tienes
class EvaluationCase(SQLModel, table=True):
    __tablename__ = "evaluation_cases"
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(index=True)
    content: Dict[str, Any] = Field(default_factory=dict, sa_type=JSON)
    created_at: datetime = Field(default_factory=datetime.utcnow)

# ESTA ES TU NUEVA TAREA: Tabla de Embeddings para el RAG
class KnowledgeEmbedding(SQLModel, table=True):
    __tablename__ = "knowledge_embeddings"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    content: str = Field(nullable=False)
    # Definimos el vector de 1536 dimensiones (OpenAI)
    embedding: Any = Field(sa_column=Column(Vector(1536))) 
    source_id: Optional[int] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)