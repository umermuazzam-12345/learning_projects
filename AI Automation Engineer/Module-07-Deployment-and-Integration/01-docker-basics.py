"""
Module 07 - Lesson 01: Docker Basics for AI Applications
=========================================================

As a MERN dev, you've probably used Docker for Node/MongoDB setups.
Now we'll apply the same concepts to containerize Python AI apps.

Think of it this way:
- package.json -> requirements.txt
- node_modules -> venv / site-packages
- Dockerfile (Node) -> Dockerfile (Python) -- same idea, different base image
- docker-compose.yml -> same tool, different services

Prerequisites:
    - Docker Desktop installed
    - Basic terminal/CLI knowledge (you already have this)
    - Python 3.10+
"""

import os
import subprocess
import json
import tempfile
from pathlib import Path


# =============================================================================
# SECTION 1: UNDERSTANDING DOCKERFILES FOR PYTHON AI APPS
# =============================================================================

# Here's your typical Node Dockerfile vs a Python AI Dockerfile side by side:

NODE_DOCKERFILE = """
# --- Your familiar Node.js Dockerfile ---
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .
EXPOSE 3000
CMD ["node", "server.js"]
"""

PYTHON_AI_DOCKERFILE_BASIC = """
# --- Python AI App Dockerfile ---
# Instead of node:18-alpine, we use python:3.11-slim
FROM python:3.11-slim

# Same concept as WORKDIR in your Node Dockerfiles
WORKDIR /app

# Copy requirements first (like copying package.json first for layer caching)
COPY requirements.txt .

# pip install instead of npm install
# --no-cache-dir keeps the image smaller (like npm ci --only=production)
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application
COPY . .

# Expose port (FastAPI default is 8000, Express default is 3000)
EXPOSE 8000

# CMD to run the app -- uvicorn is like nodemon but for Python ASGI apps
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
"""

# Requirements file for a typical AI app
REQUIREMENTS_TXT = """
# requirements.txt -- like package.json dependencies but flat
openai==1.52.0
langchain==0.3.4
chromadb==0.5.12
fastapi==0.115.3
uvicorn==0.32.0
python-dotenv==1.0.1
pydantic==2.9.2
httpx==0.27.2
"""


# =============================================================================
# SECTION 2: MULTI-STAGE BUILDS (Keeping Images Small)
# =============================================================================
# You might have seen multi-stage builds in Node for building React apps.
# Same concept here: build heavy deps in one stage, copy only what's needed.

MULTISTAGE_DOCKERFILE = """
# ---- Stage 1: Builder ----
# This stage installs all build dependencies (compilers, headers, etc.)
FROM python:3.11-slim AS builder

WORKDIR /app

# Some AI libraries (like numpy, scipy) need build tools to compile C extensions
RUN apt-get update && apt-get install -y --no-install-recommends \\
    build-essential \\
    gcc \\
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

# Install into a virtual env so we can copy it cleanly
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
RUN pip install --no-cache-dir -r requirements.txt

# ---- Stage 2: Runtime ----
# Clean image with only what we need to RUN (not build)
FROM python:3.11-slim AS runtime

WORKDIR /app

# Copy the virtual environment from builder (this is the key trick)
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy application code
COPY . .

# Non-root user for security (same best practice as Node)
RUN useradd --create-home appuser
USER appuser

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
"""
# Result: ~400MB instead of ~1.2GB for AI apps with heavy deps


# =============================================================================
# SECTION 3: DOCKER COMPOSE FOR AI APPLICATIONS
# =============================================================================
# You've used docker-compose with Node + MongoDB + Redis.
# Here's the AI equivalent: Python API + ChromaDB + Redis for caching.

DOCKER_COMPOSE_AI_APP = """
# docker-compose.yml
version: '3.9'

services:
  # --- Your AI API (like your Express server) ---
  ai-api:
    build:
      context: .
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - CHROMA_HOST=chromadb
      - CHROMA_PORT=8001
      - REDIS_URL=redis://redis:6379
    volumes:
      - ./app:/app/app          # Hot reload during dev (like nodemon)
      - ./data:/app/data        # Persist uploaded documents
    depends_on:
      - chromadb
      - redis
    restart: unless-stopped

  # --- ChromaDB (Vector Database -- like MongoDB but for embeddings) ---
  chromadb:
    image: chromadb/chroma:latest
    ports:
      - "8001:8000"
    volumes:
      - chroma_data:/chroma/chroma  # Persist vector data
    environment:
      - ANONYMIZED_TELEMETRY=False

  # --- Redis (Caching layer -- you already know this one) ---
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

  # --- (Optional) Nginx reverse proxy ---
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
    depends_on:
      - ai-api

volumes:
  chroma_data:
  redis_data:
"""


# =============================================================================
# SECTION 4: .dockerignore (Same concept as .gitignore)
# =============================================================================

DOCKERIGNORE = """
# .dockerignore -- keeps your image clean and small
# Same idea as .gitignore but for Docker builds

# Python stuff
__pycache__/
*.pyc
*.pyo
.venv/
venv/
env/
*.egg-info/

# Environment files (NEVER bake secrets into images!)
.env
.env.local
.env.production

# IDE
.vscode/
.idea/

# Git
.git/
.gitignore

# Data files (mount these as volumes instead)
data/
*.pdf
*.csv

# Docker
Dockerfile
docker-compose*.yml
.dockerignore

# Tests (for production images)
tests/
pytest.ini
"""


# =============================================================================
# SECTION 5: ENVIRONMENT MANAGEMENT
# =============================================================================

def create_docker_env_example():
    """
    Demonstrate how to handle environment variables in Docker for AI apps.

    In Express you might use: require('dotenv').config()
    In Python AI apps, same concept with python-dotenv.
    """

    # .env.example file -- commit this, not .env
    env_example = {
        "OPENAI_API_KEY": "sk-your-key-here",
        "MODEL_NAME": "gpt-4o-mini",
        "EMBEDDING_MODEL": "text-embedding-3-small",
        "CHROMA_HOST": "localhost",
        "CHROMA_PORT": "8001",
        "MAX_TOKENS": "2000",
        "TEMPERATURE": "0.7",
        "LOG_LEVEL": "INFO",
        "RATE_LIMIT_RPM": "60",      # Requests per minute
        "REDIS_URL": "redis://localhost:6379",
    }

    print("=== .env.example for AI Docker App ===")
    for key, value in env_example.items():
        print(f"{key}={value}")

    return env_example


def load_env_safely():
    """
    Production pattern: load env vars with validation.
    This runs inside your Docker container.
    """
    required_vars = ["OPENAI_API_KEY"]
    optional_vars = {
        "MODEL_NAME": "gpt-4o-mini",
        "TEMPERATURE": "0.7",
        "MAX_TOKENS": "2000",
    }

    config = {}

    # Check required vars
    missing = []
    for var in required_vars:
        value = os.environ.get(var)
        if not value:
            missing.append(var)
        else:
            config[var] = value

    if missing:
        raise EnvironmentError(
            f"Missing required environment variables: {', '.join(missing)}\n"
            f"Set them in .env file or pass via docker-compose environment section."
        )

    # Load optional vars with defaults
    for var, default in optional_vars.items():
        config[var] = os.environ.get(var, default)

    print(f"Config loaded: model={config['MODEL_NAME']}, "
          f"temp={config['TEMPERATURE']}")

    return config


# =============================================================================
# SECTION 6: DOCKERFILE FOR DIFFERENT AI USE CASES
# =============================================================================

DOCKERFILE_WITH_GPU = """
# For GPU-accelerated AI (local LLMs, image generation, etc.)
# This is like using a specialized Node base image for native addons
FROM nvidia/cuda:12.2.0-runtime-ubuntu22.04

# Install Python
RUN apt-get update && apt-get install -y python3.11 python3-pip && \\
    rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements-gpu.txt .
RUN pip install --no-cache-dir -r requirements-gpu.txt

COPY . .

# NVIDIA runtime needed -- set in docker-compose or docker run --gpus all
CMD ["python3", "main.py"]
"""

DOCKERFILE_LANGCHAIN_RAG = """
# Optimized for LangChain RAG applications
FROM python:3.11-slim

WORKDIR /app

# System deps for PDF processing (poppler) and OCR (tesseract)
RUN apt-get update && apt-get install -y --no-install-recommends \\
    poppler-utils \\
    tesseract-ocr \\
    libmagic1 \\
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Pre-download the embedding model so it's cached in the image
# (Avoids downloading on every container start)
RUN python -c "from sentence_transformers import SentenceTransformer; \\
    SentenceTransformer('all-MiniLM-L6-v2')"

COPY . .

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
"""


# =============================================================================
# SECTION 7: PRACTICAL DOCKER COMMANDS (Reference)
# =============================================================================

DOCKER_COMMANDS_CHEATSHEET = """
# ============================================================
# Docker Commands for AI Apps -- Quick Reference
# (You know docker commands from MERN, these are the same)
# ============================================================

# BUILD
docker build -t my-ai-app .                      # Build image
docker build -t my-ai-app:v1.0 .                 # Build with tag
docker build --no-cache -t my-ai-app .            # Force rebuild

# RUN
docker run -p 8000:8000 my-ai-app                # Basic run
docker run -d -p 8000:8000 my-ai-app              # Detached (background)
docker run --env-file .env -p 8000:8000 my-ai-app # With env file
docker run --gpus all my-ai-app                    # With GPU access

# COMPOSE (you know these from MERN stacks)
docker-compose up -d                              # Start all services
docker-compose down                               # Stop all
docker-compose up --build                         # Rebuild and start
docker-compose logs -f ai-api                     # Follow logs for one service
docker-compose exec ai-api bash                   # Shell into running container

# DEBUG
docker logs <container_id>                        # View logs
docker exec -it <container_id> bash               # Shell into container
docker stats                                      # Resource usage (CPU, mem)

# CLEANUP
docker system prune -a                            # Remove everything unused
docker volume prune                               # Remove unused volumes
"""


# =============================================================================
# SECTION 8: HELPER FUNCTIONS -- Generate Docker configs programmatically
# =============================================================================

def generate_dockerfile(
    app_type: str = "fastapi",
    python_version: str = "3.11",
    port: int = 8000,
    use_multistage: bool = True,
    system_deps: list = None,
) -> str:
    """
    Generate a Dockerfile for different AI app types.

    Like a create-react-app or express-generator but for Docker configs.

    Args:
        app_type: "fastapi", "langchain", "streamlit", "cli"
        python_version: Python version to use
        port: Port to expose
        use_multistage: Whether to use multi-stage build
        system_deps: Additional apt packages needed
    """

    system_deps = system_deps or []

    # CMD varies by app type
    cmd_map = {
        "fastapi": f'["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "{port}"]',
        "langchain": f'["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "{port}"]',
        "streamlit": f'["streamlit", "run", "main.py", "--server.port={port}", "--server.address=0.0.0.0"]',
        "cli": '["python", "main.py"]',
    }

    cmd = cmd_map.get(app_type, '["python", "main.py"]')

    if use_multistage:
        # Builder stage
        lines = [
            f"FROM python:{python_version}-slim AS builder",
            "WORKDIR /build",
        ]

        if system_deps:
            deps_str = " \\\n    ".join(system_deps)
            lines.append(
                f"RUN apt-get update && apt-get install -y --no-install-recommends \\\n"
                f"    {deps_str} \\\n"
                f"    && rm -rf /var/lib/apt/lists/*"
            )

        lines.extend([
            "COPY requirements.txt .",
            "RUN python -m venv /opt/venv",
            'ENV PATH="/opt/venv/bin:$PATH"',
            "RUN pip install --no-cache-dir -r requirements.txt",
            "",
            f"FROM python:{python_version}-slim",
            "WORKDIR /app",
            "COPY --from=builder /opt/venv /opt/venv",
            'ENV PATH="/opt/venv/bin:$PATH"',
        ])

        if system_deps:
            # Runtime might need shared libraries
            runtime_deps = [d for d in system_deps if d not in ["build-essential", "gcc", "g++"]]
            if runtime_deps:
                deps_str = " ".join(runtime_deps)
                lines.append(
                    f"RUN apt-get update && apt-get install -y --no-install-recommends "
                    f"{deps_str} && rm -rf /var/lib/apt/lists/*"
                )

        lines.extend([
            "COPY . .",
            "RUN useradd --create-home appuser && chown -R appuser /app",
            "USER appuser",
            f"EXPOSE {port}",
            f"CMD {cmd}",
        ])
    else:
        lines = [
            f"FROM python:{python_version}-slim",
            "WORKDIR /app",
            "COPY requirements.txt .",
            "RUN pip install --no-cache-dir -r requirements.txt",
            "COPY . .",
            f"EXPOSE {port}",
            f"CMD {cmd}",
        ]

    return "\n".join(lines)


def generate_docker_compose(
    services: dict,
    project_name: str = "ai-app"
) -> str:
    """
    Generate a docker-compose.yml from a service definition.

    Example usage:
        services = {
            "api": {"port": 8000, "env": ["OPENAI_API_KEY"]},
            "chromadb": True,
            "redis": True,
        }
    """

    compose = {
        "version": "3.9",
        "services": {},
        "volumes": {},
    }

    for name, config in services.items():
        if name == "chromadb" and config is True:
            compose["services"]["chromadb"] = {
                "image": "chromadb/chroma:latest",
                "ports": ["8001:8000"],
                "volumes": ["chroma_data:/chroma/chroma"],
            }
            compose["volumes"]["chroma_data"] = None

        elif name == "redis" and config is True:
            compose["services"]["redis"] = {
                "image": "redis:7-alpine",
                "ports": ["6379:6379"],
                "volumes": ["redis_data:/data"],
            }
            compose["volumes"]["redis_data"] = None

        elif isinstance(config, dict):
            service = {
                "build": {"context": ".", "dockerfile": "Dockerfile"},
                "ports": [f"{config.get('port', 8000)}:{config.get('port', 8000)}"],
                "env_file": [".env"],
                "restart": "unless-stopped",
            }

            depends = []
            if "chromadb" in services:
                depends.append("chromadb")
            if "redis" in services:
                depends.append("redis")
            if depends:
                service["depends_on"] = depends

            compose["services"][name] = service

    return json.dumps(compose, indent=2)


def validate_dockerfile(dockerfile_path: str) -> dict:
    """
    Basic Dockerfile validation -- checks for common mistakes.
    Like ESLint but for Dockerfiles.
    """

    issues = []
    suggestions = []

    if not os.path.exists(dockerfile_path):
        return {"valid": False, "error": "Dockerfile not found"}

    with open(dockerfile_path, "r") as f:
        content = f.read()
        lines = content.strip().split("\n")

    # Check 1: Has FROM
    if not any(line.strip().startswith("FROM") for line in lines):
        issues.append("Missing FROM instruction")

    # Check 2: COPY requirements before COPY . (layer caching)
    req_copy_line = None
    all_copy_line = None
    for i, line in enumerate(lines):
        if "COPY requirements" in line:
            req_copy_line = i
        if line.strip() == "COPY . .":
            all_copy_line = i

    if req_copy_line and all_copy_line and req_copy_line > all_copy_line:
        suggestions.append(
            "COPY requirements.txt before COPY . . for better layer caching"
        )

    # Check 3: No .env copying
    if ".env" in content and "COPY" in content:
        for line in lines:
            if "COPY" in line and ".env" in line:
                issues.append("Never COPY .env files into images! Use env_file in compose.")

    # Check 4: Running as root
    if "USER" not in content:
        suggestions.append("Consider adding a non-root USER for security")

    # Check 5: No --no-cache-dir on pip install
    if "pip install" in content and "--no-cache-dir" not in content:
        suggestions.append("Add --no-cache-dir to pip install to reduce image size")

    return {
        "valid": len(issues) == 0,
        "issues": issues,
        "suggestions": suggestions,
    }


# =============================================================================
# SECTION 9: HEALTH CHECK PATTERNS
# =============================================================================

DOCKERFILE_WITH_HEALTHCHECK = """
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

# Health check -- Docker will ping this endpoint periodically
# Same concept as health checks in your Express apps
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \\
    CMD python -c "import httpx; httpx.get('http://localhost:8000/health')" || exit 1

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
"""

# FastAPI health endpoint to go with the above
HEALTH_ENDPOINT_CODE = '''
from fastapi import FastAPI
import openai
import time

app = FastAPI()

@app.get("/health")
async def health_check():
    """
    Health check endpoint -- Docker HEALTHCHECK hits this.
    Like your Express app.get('/health', ...) pattern.
    """
    status = {"status": "healthy", "timestamp": time.time()}

    # Check OpenAI connectivity
    try:
        client = openai.OpenAI()
        client.models.list()
        status["openai"] = "connected"
    except Exception as e:
        status["openai"] = f"error: {str(e)}"
        status["status"] = "degraded"

    return status
'''


# =============================================================================
# MAIN: Demo all the concepts
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Docker Basics for AI Applications")
    print("=" * 60)

    # --- Demo 1: Generate a Dockerfile ---
    print("\n--- Generated Dockerfile (FastAPI AI App) ---")
    dockerfile = generate_dockerfile(
        app_type="fastapi",
        python_version="3.11",
        port=8000,
        use_multistage=True,
        system_deps=["build-essential", "poppler-utils"],
    )
    print(dockerfile)

    # --- Demo 2: Generate docker-compose ---
    print("\n--- Generated docker-compose.yml ---")
    compose = generate_docker_compose(
        services={
            "api": {"port": 8000},
            "chromadb": True,
            "redis": True,
        },
        project_name="my-ai-project"
    )
    print(compose)

    # --- Demo 3: Environment management ---
    print("\n--- Environment Configuration ---")
    env_config = create_docker_env_example()

    # --- Demo 4: Show Dockerfile examples ---
    print("\n--- Multi-Stage Dockerfile ---")
    print(MULTISTAGE_DOCKERFILE)

    print("\n--- Docker Compose for AI Stack ---")
    print(DOCKER_COMPOSE_AI_APP)

    print("\n--- Docker Commands Cheatsheet ---")
    print(DOCKER_COMMANDS_CHEATSHEET)

    # --- Demo 5: Validate a Dockerfile ---
    print("\n--- Dockerfile Validator ---")
    # Create a temp Dockerfile to validate
    with tempfile.NamedTemporaryFile(mode="w", suffix="Dockerfile", delete=False) as f:
        f.write("FROM python:3.11-slim\nCOPY . .\nRUN pip install -r requirements.txt\n")
        temp_path = f.name

    result = validate_dockerfile(temp_path)
    print(f"Valid: {result['valid']}")
    print(f"Issues: {result.get('issues', [])}")
    print(f"Suggestions: {result.get('suggestions', [])}")
    os.unlink(temp_path)

    print("\n" + "=" * 60)
    print("Key Takeaways for MERN Developers:")
    print("=" * 60)
    print("""
    1. Dockerfile structure is nearly identical to what you know from Node
    2. requirements.txt = package.json (copy first for layer caching!)
    3. Multi-stage builds save 60-70% image size for AI apps
    4. docker-compose works the same -- just different services
    5. NEVER bake API keys into images -- use env_file or secrets
    6. Health checks are crucial for AI apps (they can be slow to start)
    7. GPU containers need nvidia/cuda base image + --gpus flag
    """)
