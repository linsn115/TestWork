# Auto Test Platform Backend

## Quick Start

For PostgreSQL-based development:

```bash
pip install -e .[dev]
alembic upgrade head
uvicorn app.main:app --reload
```

For local frontend integration without PostgreSQL, use the SQLite launcher:

```powershell
.\.venv\Scripts\python run_local_sqlite.py
```

## Structure

- `app/`: FastAPI application source.
- `alembic/`: database migration scripts.
- `sql/`: PostgreSQL DDL scripts.
- `tests/`: SQLite-backed API, workflow, and contract tests.

## Current Scope

The backend currently provides:

- FastAPI app entrypoint, middleware, exception handling, and OpenAPI docs.
- SQLAlchemy models and services for projects, requirements, reviews, test points, test cases, executions, bugs, and reports.
- Drilldown APIs for requirements and reviews.
- Filterable list APIs used by the frontend workbench.
- API contract tests for frontend-critical paths, response envelopes, pagination payloads, and detail fields.

## Checks

```powershell
.\.venv\Scripts\python -m pytest -q
```
