from typing import List, Optional
from pydantic import BaseModel, Field

# Structures for Case Generation (LLM Output)

class RoleProfile(BaseModel):
    role_name: str = Field(description="Nombre del rol (ej: Backend Developer, QA).")
    public_profile: str = Field(description="Responsabilidad principal y percepción pública.")
    behavioral_focus: str = Field(description="Tendencias de comportamiento (ej: analítico, conciliador).")
    private_instruction: str = Field(description="Instrucción sutil de comportamiento reservada para el participante.")
    tech_skills: Optional[List[str]] = Field(default=[], description="Habilidades técnicas sugeridas (opcional).")

class CaseIntervention(BaseModel):
    phase_name: str = Field(description="Nombre o número de la fase.")
    description: str = Field(description="Breve descripción de la situación o desafío.")
    goal: str = Field(default="", description="Objetivo de la fase, qué se busca lograr o provocar en el equipo.")
    communication_message: str = Field(description="Guion o mensaje textual simulado (cliente, jefe, etc).")
    pressure_element: str = Field(description="Elemento de presión o cambio introducido.")
    duration_minutes: Optional[int] = Field(None, description="Duración sugerida para esta fase.")

class CaseContext(BaseModel):
    company_name: str = Field(description="Nombre ficticio de la empresa.")
    project_name: str = Field(description="Nombre del proyecto.")
    project_description: str = Field(description="Descripción del desafío y objetivos.")
    technical_requirements: List[str] = Field(description="Requerimientos técnicos iniciales para el desarrollo.")

class EvaluationGuide(BaseModel):
    behaviors_to_observe: List[str] = Field(default=[], description="Lista de comportamientos clave a observar.")
    key_moments: List[str] = Field(default=[], description="Momentos del caso críticos para la evaluación.")

class GeneratedCase(BaseModel):
    title: str = Field(description="Título del caso.")
    context: CaseContext
    roles: List[RoleProfile]
    timeline: List[CaseIntervention] = Field(description="Secuencia de intervenciones o momentos clave.")
    evaluation_guide: EvaluationGuide

# Structures for Prompt Input (LLM Input)

class CaseGenerationRequest(BaseModel):
    topic: Optional[str] = Field(None, description="Tema sugerido (opcional).", max_length=100)
    evaluation_skills: List[str] = Field(..., description="Lista de habilidades a evaluar.", min_length=1, max_length=10)
    participant_count: int = Field(6, description="Número de participantes.", ge=1, le=10)
    session_duration_minutes: int = Field(60, description="Duración total de la simulación en minutos.", ge=15, le=180)

    model_config = {
        "json_schema_extra": {
            "example": {
                "topic": "Gestión de Crisis en Servidores de Alta Disponibilidad",
                "evaluation_skills": ["Liderazgo Técnico", "Comunicación Asertiva", "Gestión del Estrés"],
                "participant_count": 5,
                "session_duration_minutes": 45
            }
        }
    }