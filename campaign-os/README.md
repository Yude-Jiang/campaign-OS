# Campaign OS

FastAPI/Pydantic project skeleton for campaign domain models and schemas.

This initial repository contains structure only: domain entities, Pydantic schemas,
an application entrypoint, and basic tests. Business logic is intentionally omitted.

## Quickstart

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
pytest
uvicorn app.main:app --reload
```
