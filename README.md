# Evaluation Case Generator Microservice

Backend service responsible for automatically generating, validating, and persisting evaluation cases (role-play simulations) using OpenAI (GPT-4) and Pydantic.

## 🛠 Tech Stack
- **Framework**: FastAPI (Async)
- **AI**: OpenAI API (GPT-4o)
- **Database**: PostgreSQL + Asyncpg + SQLModel
- **Package Manager**: Poetry
- **Testing**: Pytest + Pytest-Asyncio + Httpx

## 📂 Structure
- `app/`: Source code.
  - `routers.py`: HTTP Controllers.
  - `services.py`: Business logic and OpenAI integration.
  - `schemas.py`: Pydantic DTOs and Validations.
  - `models.py`: Database Models.
- `tests/`: Fixtures and Integration Tests.

## 🚀 Initial Setup

### Prerequisites
- Python 3.11+
- Poetry
- PostgreSQL (Local or Supabase)

### Installation
1. Clone the repository.
2. Install dependencies:
   ```bash
   poetry install
   ```
3. Configure environment variables:
   Rename `.env.example` to `.env` (if it exists) or create a new one:
   ```ini
   DATABASE_URL=postgresql+asyncpg://user:password@host:port/dbname
   OPENAI_API_KEY=sk-...
   OPENAI_MODEL=gpt-4o
   OPENAI_TIMEOUT=60
   ```
   > **DB Note**: If using Supabase with pooling, ensure you use port **5432** (Session Mode) for `asyncpg` compatibility.

## 🏃‍♂️ Running

Start the development server:
```bash
poetry run uvicorn app.main:app --reload
```
The API will be available at: [http://localhost:8000](http://localhost:8000)

## 📖 API Documentation
Swagger UI available automatically at:
- [http://localhost:8000/docs](http://localhost:8000/docs)

The main endpoint is `POST /api/v1/generate-case`.

## 🧪 Testing

The project includes End-to-End (E2E) tests that validate the full flow using Mocks to avoid consuming OpenAI credits.

- **Run all tests**:
  ```bash
  poetry run pytest
  ```
- **View coverage report**:
  ```bash
  poetry run pytest --cov=app tests/
  ```