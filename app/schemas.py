from typing import List, Optional
from enum import Enum
from pydantic import BaseModel, Field

# Constants for Validation
class AllowedSkills(str, Enum):
    LIDERAZGO = "Liderazgo"
    LIDERAZGO_SITUACIONAL = "Liderazgo situacional"
    RESISTENCIA_FRUSTRACION = "Resistencia a la frustración"
    GESTION_EMOCIONAL = "Gestión emocional"
    RESOLUCION_CONFLICTOS = "Resolución de conflictos"
    ARGUMENTACION = "Argumentación"
    AGILIDAD_GESTION_TIEMPO = "Agilidad y gestión del tiempo"
    CONSTRUCCION_COLECTIVA = "Construcción colectiva"
    COMUNICACION_ASERTIVA = "Comunicación asertiva"
    PARTICIPACION_COMUNICACION = "Participación - Comunicación"
    ESCUCHA = "Escucha"
    FLEXIBILIDAD_ADAPTABILIDAD = "Flexibilidad y adaptabilidad"
    MANEJO_SITUACION = "Manejo de la situación"
    ROL_IDENTIDAD = "Rol e identidad"
    APORTES_SIGNIFICATIVOS = "Aportes significativos en la sesión"
    DESARROLLO_SI_MISMO = "Desarrollo de sí mismo"

# Structures for Case Generation (LLM Output)

class RoleProfile(BaseModel):
    role_name: str = Field(description="Nombre del rol (ej: Backend Developer, QA).")
    public_profile: str = Field(description="Perfil breve y descriptivo (1-2 frases).")
    activities: List[str] = Field(description="Lista de responsabilidades y actividades principales del rol en este caso.")
    behavioral_focus: Optional[str] = Field(None, description="Tendencias de comportamiento (ej: analítico, conciliador).")
    private_instruction: str = Field(description="Instrucción sutil de comportamiento (SIN prefijos como 'Actitud Secreta').")
    tech_skills: Optional[List[str]] = Field(default=[], description="Habilidades técnicas sugeridas (opcional).")

class CaseIntervention(BaseModel):
    phase_name: str = Field(description="Nombre o número de la fase.")
    description: str = Field(description="Breve descripción de la situación o desafío.")
    goal: str = Field(default="", description="Objetivo de la fase, qué se busca lograr o provocar en el equipo.")
    communication_message: str = Field(description="Guion o mensaje textual simulado (cliente, jefe, etc). Solicita un entregable.")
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
    title: str = Field(description="Título corto y llamativo del caso (Máx 7 palabras).")
    case_objective: str = Field(description="Objetivo general del caso (corto).")
    context: CaseContext
    roles: List[RoleProfile]
    timeline: List[CaseIntervention] = Field(description="Secuencia de intervenciones o momentos clave.")
    evaluation_guide: EvaluationGuide
    logistics: List[str] = Field(default=[], description="Reglas logísticas y de protocolo.")

# Structures for Prompt Input (LLM Input)

class CaseGenerationRequest(BaseModel):
    topic: Optional[str] = Field(None, description="Tema sugerido (opcional).", max_length=100)
    evaluation_skills: List[AllowedSkills] = Field(..., description="Lista de habilidades a evaluar (Debe ser una de las 16 permitidas).", min_length=1, max_length=10)
    participant_count: int = Field(6, description="Número de participantes.", ge=1, le=10)
    session_duration_minutes: int = Field(60, description="Duración total de la simulación en minutos.", ge=15, le=180)

    model_config = {
        "json_schema_extra": {
            "example": {
                "topic": "Inicio de un proyecto de software con un equipo recién conformado y plazos exigentes",
                "evaluation_skills": ["Rol e identidad", "Liderazgo", "Participación - Comunicación", "Agilidad y gestión del tiempo", "Flexibilidad y adaptabilidad"],
                "participant_count": 5,
                "session_duration_minutes": 30
            }
        }
    }