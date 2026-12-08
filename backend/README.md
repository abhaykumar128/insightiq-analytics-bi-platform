# Backend Service — Analytics Engineering & BI Platform

Modular asynchronous REST API engineered with **FastAPI**, **SQLAlchemy 2.0**, **Asyncpg/Psycopg3**, and **Pydantic Settings**. It manages connections to the PostgreSQL dimensional warehouse, exposes business intelligence endpoints, and provides system observability.

---

## 1. Architecture & Folder Organization

```
backend/
├── app/
│   ├── api/
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   └── health.py            # /health & /health/database routes
│   │   ├── __init__.py
│   │   └── router.py                # Versioned router aggregator (/api/v1)
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py                # Pydantic Settings & environment variables
│   │   ├── logging.py               # Structured logger with colorized & JSON formatters
│   │   └── exceptions.py            # Centralized domain exceptions & HTTP error handlers
│   ├── database/
│   │   ├── __init__.py
│   │   ├── connection.py            # Async engine, connection pool & ping health check
│   │   └── session.py               # Async session generator & SQLAlchemy Base model
│   ├── models/                      # SQLAlchemy ORM dimensional & fact models
│   ├── schemas/                     # Pydantic request/response DTO contracts
│   ├── services/                    # Business logic, KPI engines, cohort calculations
│   ├── repositories/                # Data access layer & analytical warehouse queries
│   ├── utils/                       # Common math, date, and formatting utilities
│   └── main.py                      # Application factory, lifespan, CORS, and startup
├── tests/                           # Pytest test suite
│   ├── __init__.py
│   ├── conftest.py                  # Async client fixtures & environment isolation
│   ├── test_config.py               # Configuration & URL assembly tests
│   └── test_health.py               # Health & database connectivity mock tests
├── .env.example                     # Environment configuration template
├── requirements.txt                 # Pinned dependencies
└── README.md                        # Documentation
```

---

## 2. Prerequisites

- **Python**: Version 3.11 or later
- **PostgreSQL**: Version 15 or 16 (`analytics_warehouse`) or Docker container

---

## 3. Setup & Installation

### Step 1: Create a Python Virtual Environment
Navigate to the `backend/` directory and create an isolated virtual environment:

```bash
# On Windows (PowerShell)
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# On Linux / macOS
cd backend
python3 -m venv .venv
source .venv/bin/activate
```

### Step 2: Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 3: Configure Environment Variables
Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Customize the database credentials in `.env` if your PostgreSQL installation differs from the defaults:
```env
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=analytics_warehouse
POSTGRES_USER=analytics_user
POSTGRES_PASSWORD=your_secure_password_placeholder
```

---

## 4. Running the Development Server

Start the Uvicorn ASGI server with hot-reload enabled:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The backend starts independently without requiring the frontend.

### Accessing Interactive API Documentation
- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)
- **OpenAPI JSON Spec**: [http://localhost:8000/openapi.json](http://localhost:8000/openapi.json)

---

## 5. Health & Diagnostics Endpoints

| Endpoint | Method | Description | Success Code | Failure Code |
| :--- | :--- | :--- | :--- | :--- |
| `/health` | `GET` | Validates API process uptime, version, and active environment. | `200 OK` | `500` |
| `/health/database` | `GET` | Executes `SELECT 1` ping query against PostgreSQL warehouse, reporting latency (ms) and connection pool metrics. | `200 OK` | `503 Service Unavailable` |
| `/api/v1/health` | `GET` | Versioned alias for `/health`. | `200 OK` | `500` |
| `/api/v1/health/database`| `GET` | Versioned alias for `/health/database`. | `200 OK` | `503 Service Unavailable` |

### Sample Response (`GET /health`):
```json
{
  "status": "healthy",
  "app_name": "Analytics Engineering & BI Reporting API",
  "version": "1.0.0",
  "environment": "development",
  "timestamp": "2026-11-23T04:45:00.123456Z"
}
```

### Sample Response (`GET /health/database`):
```json
{
  "status": "connected",
  "database": "analytics_warehouse",
  "host": "localhost",
  "port": 5432,
  "latency_ms": 1.45,
  "pool": {
    "size": 10,
    "checked_in": 10,
    "checked_out": 0,
    "overflow": 0
  },
  "message": null,
  "error": null,
  "timestamp": "2026-11-23T04:45:01.654321Z"
}
```

---

## 6. Running Unit & Integration Tests

The test suite validates configuration defaults, CORS origin parsing, health route behaviors, and database connection degradation handling:

```bash
pytest
```

To run with verbose output and coverage report:
```bash
pytest -v --tb=short
```
