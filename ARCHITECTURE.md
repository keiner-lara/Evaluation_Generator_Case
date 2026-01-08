# Arquitectura del Proyecto (Belabs AI Case Generator)

Este proyecto sigue una **Arquitectura Modular por Capas** (Domain-Driven Design simplificado).
El objetivo es que múltiples desarrolladores puedan trabajar en funcionalidades paralelas (RAG, PDF, Endpoints) sin generar conflictos de código.

## 🔄 Guía de Migración de Archivos (Sprint 1 -> Sprint 2)

Para facilitar la transición, aquí tienes el mapeo de dónde quedaron los archivos originales y por qué cambiaron de nombre.

| Archivo Antiguo | Nueva Ubicación | Razón del Cambio |
| :--- | :--- | :--- |
| `app/routers.py` | **`app/api/v1/endpoints/generation.py`** | Ahora los endpoints están separados por funcionalidad. El archivo original mezclaba generación con orquestación. El enrutador principal ahora es `api/v1/router.py`. |
| `app/services.py` | **`app/domain/services/case_generator.py`** | "Services" era muy genérico. Ahora el nombre refleja que contiene **lógica de negocio específica** para generar casos con OpenAI. |
| `app/schemas.py` | **`app/domain/models/case_schemas.py`** | "Schemas" es ambiguo. Ahora vive en el **Dominio** porque define la estructura de datos pura (Pydantic) que usa el negocio. |
| `app/models.py` | **`app/infra/database/models.py`** | Estos son modelos **SQL** (tablas). Pertenecen a la **Infraestructura** de base de datos, no al dominio lógico. |
| `app/database.py` | **`app/infra/database/session.py`** | Este archivo solo maneja la conexión y sesión, no "toda la base de datos". El nombre `session` es más preciso. |
| `app/pdf_service.py` | **`app/infra/pdf/fpdf_service.py`** | Se movió a Infra porque `fpdf2` es un detalle técnico. Si mañana usamos otra librería, crearemos otro archivo aquí sin romper el dominio. |
| `app/prompts.py` | **`app/domain/services/prompts.py`** | Los prompts son reglas de negocio, por eso viven en el Dominio junto a los servicios. |
| `app/config.py` | **`app/core/config.py`** | Configuraciones transversales movidas al núcleo (Core) de la app. |

> **Nota:** `app/main.py` se mantiene en la raíz de `app/` como punto de entrada.

## 🗺️ Mapa de Navegación

El código vive dentro de `app/` y se divide en 3 capas principales:

### 1. 🌐 API (`app/api/`)
**Responsabilidad:** Recibir peticiones HTTP, validar entradas y devolver respuestas.
*   **Quién trabaja aquí:** Samuel (Ajuste de endpoints), Keiner (Nuevos endpoints de carga).
*   **Regla:** Aquí NO va lógica de negocio. Solo se llama a la capa `domain`.

### 2. 🧠 DOMAIN (`app/domain/`)
**Responsabilidad:** El "Cerebro" de la aplicación. Lógica de negocio, reglas y orquestación.
*   **`models/`**: Esquemas de datos (Pydantic). Aquí definimos qué estructura tiene un "Caso" o un "Documento".
*   **`services/`**: Donde ocurre la magia.
    *   `case_generator.py`: Lógica de OpenAI.
    *   `rag_workflow.py`: (Carlos) Lógica para convertir texto a embeddings y armar el prompt.
    *   `pdf_generator.py`: (Diego) Lógica que decide qué contenido va al PDF.
*   **Regla:** Esta capa NO debe saber si usamos Postgres o MySQL, ni si usamos FPDF2 o ReportLab. Solo define "qué" se hace.

### 3. 🔌 INFRA (`app/infra/`)
**Responsabilidad:** Herramientas técnicas, bases de datos y librerías externas.
*   **`database/`**: Modelos SQL (Tablas) y conexión. (Keiner: Aquí va pgvector).
*   **`pdf/`**: Implementación dura de la librería de PDF (fpdf2).
*   **`external/`**: Clientes de OpenAI, Azure, etc.

---

## 👷 Guía de Trabajo por Tarea (Sprint 2)

### 📄 Tarea: Generación de PDF (Diego & Samuel)
1.  **Diego:** Trabaja en `app/infra/pdf/fpdf_service.py` para diseñar el layout visual.
2.  **Diego:** Expón la función en `app/domain/services/pdf_generator.py` (aunque sea un wrapper simple por ahora).
3.  **Samuel:** Ve a `app/api/v1/endpoints/generation.py` e importa el servicio de dominio para devolver el PDF.

### 🤖 Tarea: RAG y Embeddings (Carlos & Keiner)
1.  **Keiner:** Define la tabla con vectores en `app/infra/database/models.py`.
2.  **Carlos:** Crea el cliente de embeddings en `app/infra/external/openai_client.py`.
3.  **Carlos:** Escribe la lógica de flujo (Ingesta -> Chunking -> Embedding) en `app/domain/services/rag_workflow.py`.

---

## 🐳 Docker y Entorno
El proyecto está 100% dockerizado.
*   **Iniciar:** `docker compose up --build`
*   **Detener:** `docker compose down`
*   **La DB:** Incluye `pgvector` pre-instalado en el puerto 5432.