# Use a lightweight Python 3.11 image
FROM python:3.11-slim

# Environment variables to optimize Python in Docker
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    # Add the current directory to PythonPath to avoid import errors
    PYTHONPATH=/code

# Working directory inside the container
WORKDIR /code

# Install system dependencies required to compile packages (such as asyncpg)
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    curl \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Install Poetry
RUN pip install poetry

# Configure Poetry to NOT create a virtual environment (the container IS already the environment)
RUN poetry config virtualenvs.create false

# Copy only dependency files first (to leverage Docker's cache)
COPY pyproject.toml poetry.lock /code/

# Install dependencies
RUN poetry install --no-interaction --no-ansi

# Now copy all project source code
COPY . /code

# Expose the port where FastAPI runs
EXPOSE 8000

# Command to start the app
# Note: Since main.py is inside the 'app' folder, it's called "app.main:app"
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]