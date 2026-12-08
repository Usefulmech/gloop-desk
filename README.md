# GloopDesk Customer Support

GloopDesk is a customer support ticketing system for submitting requests, following replies, and tracking ticket status. This repository is organized so frontend and backend work can be developed independently.

## Project structure

```text
backend/
  app/
    db/
      database.py  Database engine, session, and Base
    models/
      models.py    SQLAlchemy models
    schemas/
      schemas.py   Pydantic request/response schemas
    security/
      auth.py      Bcrypt password helpers
    main.py        FastAPI application and API routes
  requirements.txt
  .env.example
docs/
  project-brief.md
  reference/       Supplied UI screenshots
frontend/
  css/styles.css
  js/app.js
  index.html
```

## Run locally

### Backend

From the project root in PowerShell:

```powershell
if (-not (Test-Path backend\.env)) { Copy-Item backend\.env.example backend\.env }
# Edit backend\.env with your local database credentials.
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r backend\requirements.txt
uvicorn app.main:app --reload --app-dir backend
```

The API health check is at `http://localhost:8000/health`; interactive API documentation is at `http://localhost:8000/docs`. Use the docs page to try API requests.

API routes are currently defined in `backend/app/main.py`; bcrypt helpers are in `backend/app/security/auth.py`. The existing `api/routes/` package is unused starter scaffolding. See [the collaboration guide](collaboration.md) for the API contract and file responsibilities.

### Frontend

In another terminal, from the project root:

```powershell
py -m http.server 5500 --directory frontend
```

Open `http://localhost:5500`. The frontend expects the API at `http://localhost:8000`; the backend includes CORS configuration for local browser requests.

## Team workflow

- Keep frontend changes in `frontend/` and backend changes in `backend/`.
- Use short feature branches, for example `feature/ticket-messages` or `feature/ticket-list`.
- Do not commit `.env` files, passwords, or other credentials. Use `backend/.env.example` as a template for local configuration.
- Read [the project brief](docs/project-brief.md) before implementing a feature.
