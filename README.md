# GloopDesk Customer Support

GloopDesk is a customer support ticketing system for submitting requests, following replies, and tracking ticket status. This repository is organized so frontend and backend work can be developed independently.

## Project structure

```text
backend/
  app/
    auth.py        Registration/login routes and bcrypt helpers (to implement)
    ticket.py      Ticket API routes (to implement)
    db/            Database connection and session setup
    models/        SQLAlchemy models
    schemas/       Pydantic request/response schemas
    main.py        FastAPI application and health check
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
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r backend\requirements.txt
uvicorn app.main:app --reload --app-dir backend
```

The starter API health check is at `http://localhost:8000/health`; interactive API documentation is at `http://localhost:8000/docs`. Use the docs page to try API requests while learning the endpoints.

Backend feature routes belong directly in `backend/app/auth.py` and `backend/app/ticket.py`. `main.py` registers their routers. The existing `api/routes/` package is unused starter scaffolding; do not add feature routes there. See [the collaboration guide](collaboration.md) for the API contract and file responsibilities.

### Frontend

In another terminal, from the project root:

```powershell
py -m http.server 5500 --directory frontend
```

Open `http://localhost:5500`. The frontend expects the API at `http://localhost:8000`. Its ticket and account screens are connected to the expected API paths, but those endpoints still need to be implemented by the team. Browser requests between these two local addresses may need CORS configuration; it is intentionally not included in this beginner scaffold.

## Team workflow

- Keep frontend changes in `frontend/` and backend changes in `backend/`.
- Use short feature branches, for example `feature/ticket-messages` or `feature/ticket-list`.
- Do not commit `.env` files, passwords, or other credentials. Use `backend/.env.example` as a template for local configuration.
- Read [the project brief](docs/project-brief.md) before implementing a feature.
