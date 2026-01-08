# Arquitectura del Proyecto (Belabs AI Case Generator)

Este proyecto sigue una **Arquitectura Modular por Capas** basada en principios de **Clean Architecture** e **Inversión de Dependencias**.

El objetivo es desacoplar completamente la Lógica de Negocio (Domain) de las herramientas externas (OpenAI, SQLModel, FPDF), permitiendo cambiar de librerías o bases de datos sin romper el núcleo de la aplicación.

## 🔄 Guía de Migración de Archivos

Para facilitar la transición, aquí tienes el mapeo de los cambios principales.

| Archivo Antiguo | Nueva Ubicación | Razón del Cambio |
| :--- | :--- | :--- |
| `app/routers.py` | **`app/api/v1/endpoints/generation.py`** | Los endpoints ahora inyectan dependencias y orquestan el flujo. |
| `app/services.py` | **`app/domain/services/case_generator.py`** | Lógica de negocio pura. **Ya no importa OpenAI directamente**. |
| `app/schemas.py` | **`app/domain/models/case_schemas.py`** | Estructuras de datos (Pydantic) del negocio. |
| `app/models.py` | **`app/infra/database/models.py`** | Modelos SQL (Tablas) exclusivos de Infraestructura. |
| `app/pdf_service.py` | **`app/infra/pdf/fpdf_service.py`** | Implementación concreta de la librería de PDF. |
| `(Nuevo)` | **`app/domain/interfaces.py`** | **Contratos (Protocolos)** que definen qué necesita el dominio. |
| `(Nuevo)` | **`app/infra/external/openai_provider.py`** | Implementación concreta que habla con la API de OpenAI. |

---

## 🗺️ Mapa de Navegación y Responsabilidades

### 1. 🌐 API (`app/api/`) - "El Enchufe"
**Responsabilidad:** Entrada y Salida HTTP.
*   **Función Clave:** Realiza la **Inyección de Dependencias**. Conecta las implementaciones de `infra` con los servicios de `domain`.
*   **Regla:** Aquí NO va lógica de negocio. Solo validación de entrada y formateo de respuesta.

### 2. 🧠 DOMAIN (`app/domain/`) - "El Núcleo"
**Responsabilidad:** Reglas de negocio agnósticas.
*   **`interfaces.py`:** Define los contratos (`LLMProvider`, `CaseRepository`, `PDFGenerator`). Dice *qué* se necesita, no *cómo* se hace.
*   **`services/`**: Lógica que usa las interfaces.
    *   Ejemplo: `case_generator.py` llama a `self.llm.generate()`. No sabe si es GPT-4 o Llama 3.
*   **Regla de Oro:** **PROHIBIDO importar librerías externas** (como `openai`, `sqlmodel`, `fpdf`) dentro de esta capa.

### 3. 🔌 INFRA (`app/infra/`) - "Los Obreros"
**Responsabilidad:** Implementar los detalles técnicos sucios.
*   **`database/`**: Implementa `CaseRepository` usando SQLModel/Postgres.
*   **`external/`**: Implementa `LLMProvider` usando el cliente de OpenAI.
*   **`pdf/`**: Implementa `PDFGenerator` usando FPDF2.

---

## 👷 Guía de Trabajo por Tarea (Sprint 2)

### 📄 Tarea: Generación de PDF (Diego & Samuel)
1.  **Diego (Infra):** Trabaja en `app/infra/pdf/fpdf_service.py`. Asegúrate de cumplir con la interfaz `PDFGenerator` definida en Dominio.
2.  **Samuel (API):** En `app/api/v1/endpoints/generation.py`, inyecta la dependencia `FPDFService` en el endpoint.

### 🤖 Tarea: RAG y Embeddings (Carlos & Keiner)
1.  **Carlos (Domain):** Define la interfaz `EmbeddingProvider` en `interfaces.py`.
2.  **Carlos (Infra):** Implementa esa interfaz en `app/infra/external/openai_provider.py` (o uno nuevo).
3.  **Keiner (Infra):** Modifica `app/infra/database/models.py` para agregar soporte `pgvector`.

---

## 🐳 Docker y Entorno
El proyecto está 100% dockerizado.
*   **Iniciar:** `docker compose up --build`
*   **Detener:** `docker compose down`
*   **La DB:** Incluye `pgvector` pre-instalado en el puerto 5432.