# GloopDesk Collaboration Guide

This guide helps the team work in parallel, combine frontend and backend changes, and agree on how those parts communicate.

## 1. Where to work

Keep changes in the folder for the part of the application they belong to:

| Work | Folder |
|---|---|
| Page structure | `frontend/index.html` |
| Browser interactions and API requests | `frontend/js/` |
| Page appearance | `frontend/css/` |
| FastAPI app and router registration | `backend/app/main.py` |
| Registration, login, and bcrypt password helpers | `backend/app/auth.py` |
| Ticket API endpoints | `backend/app/ticket.py` |
| SQLAlchemy engine, base class, and database session dependency | `backend/app/db/__init__.py` |
| SQLAlchemy table classes | `backend/app/models/__init__.py` |
| Pydantic request and response schemas | `backend/app/schemas/__init__.py` |

Use the API request and response shapes in this guide as the team contract. Frontend and backend contributors should implement the same paths and field names. If a change is needed, coordinate it with the lead and update this guide and both sides of the code together.

### Backend file layout

Put the endpoint modules directly inside `backend/app/`. Do not create another `api/routes/` level for this project:

```text
backend/app/
  main.py       # Creates the FastAPI app and connects the routers
  auth.py       # Register/login routes and bcrypt password helpers
  ticket.py     # Ticket routes: list, read, create, update, and messages
  db/
    __init__.py # SQLAlchemy engine, Base, and get_db dependency
  models/
    __init__.py # User, Ticket, TicketCategory, and TicketMessage tables
  schemas/
    __init__.py # Auth, ticket, and message request/response schemas
```

`auth.py` and `ticket.py` define FastAPI `APIRouter` objects. `main.py` imports those routers and calls `app.include_router(...)` for each one. The Python file `ticket.py` is singular, but its URL paths use `/tickets` because those paths represent the ticket collection.

The existing `api/routes/` package is starter scaffolding; do not add feature endpoints there. The `auth.py` and `ticket.py` modules still need to be created. The `db/__init__.py`, `models/__init__.py`, and `schemas/__init__.py` files already exist as placeholders and should be filled in.

This flattens the **endpoint files** into `app/`. The existing `db/`, `models/`, and `schemas/` folders stay as they are because they group database connection code, table definitions, and data validation respectively; they are not extra route layers.

For example, `ticket.py` defines a router and a function for `GET /tickets`. When FastAPI starts, `main.py` registers that router, making the function available at that URL. The route function uses a schema to validate inputs, uses the database session to read or change SQLAlchemy models, and returns data that FastAPI serializes as JSON.

## 2. Branch and change workflow

Use a separate branch for each task. Start from the latest `main`:

```powershell
git switch main
git pull
git switch -c feature/ticket-list-api
```

Suggested branch prefixes:

- `feature/` for new functionality, such as `feature/ticket-list-ui`
- `fix/` for bug fixes, such as `fix/ticket-status-update`
- `docs/` for documentation, such as `docs/collaboration-guide`

Make focused commits with descriptive messages, then push your branch:

```powershell
git add backend
git commit -m "Add ticket list endpoint"
git push -u origin feature/ticket-list-api
```

Replace `backend` with the files or folder you changed. Open a pull request on GitHub if the team is using PRs; otherwise, coordinate with the lead before merging. For now, this is a team workflow, not a technical restriction: the team can decide who merges changes into `main`.

After a change is merged, update your local `main` before starting another task:

```powershell
git switch main
git pull
```

Avoid having multiple people edit the same file at the same time. If that is necessary, agree on the change first and coordinate who merges it.

## 3. Agreeing and implementing a feature

For each feature:

1. Describe what the user should be able to do.
2. Use the endpoint, HTTP method, request fields, and response fields below.
3. The backend contributor implements and tests the endpoint in FastAPI, initially using `/docs` or Postman.
4. The frontend contributor connects the screen to that endpoint with `fetch()`.
5. Test the complete flow with the frontend, FastAPI, and MySQL running.
6. If the contract needs to change, coordinate with the lead, update this guide, and update both frontend and backend together.

Keep data in each contributor's own local MySQL database during development. Use `backend/.env.example` as the template for local configuration. Each person creates their own `backend/.env`; never commit that file or share real passwords in chat or source code.

## 4. API contract

The frontend sends requests to `http://localhost:8000`. Implement the routes and field names below. Ticket requests include a `user_id` as described below; `frontend/js/app.js` now sends it on those requests.

All request and response bodies use JSON. Query parameters are shown explicitly. These endpoints still need to be implemented in the backend.

### Register

`POST /auth/register`

Request:

```json
{
  "name": "Maya Lin",
  "email": "maya@example.com",
  "password": "example-password"
}
```

Success response (`201 Created` recommended):

```json
{
  "user": {
    "id": 1,
    "name": "Maya Lin",
    "email": "maya@example.com"
  }
}
```

### Log in

`POST /auth/login`

Request:

```json
{
  "email": "maya@example.com",
  "password": "example-password"
}
```

Success response (`200 OK`):

```json
{
  "user": {
    "id": 1,
    "name": "Maya Lin",
    "email": "maya@example.com"
  }
}
```

Do not return the password or its hash. The project brief calls for basic registration and login, not JWTs or protected routes.

### List the current user's tickets

`GET /tickets?user_id=1`

Success response (`200 OK`):

```json
{
  "tickets": [
    {
      "id": 12,
      "user_id": 1,
      "subject": "Duplicate charge",
      "description": "I was charged twice for my order.",
      "category": "Billing & Payments",
      "status": "Open",
      "created_at": "2026-12-07T09:00:00",
      "updated_at": "2026-12-07T09:00:00",
      "messages": []
    }
  ]
}
```

Return only tickets whose `user_id` matches the query parameter. Each ticket must have `id`, `user_id`, `subject`, `description`, `category`, `status`, `created_at`, `updated_at`, and a `messages` array.

### Get one of the current user's tickets

`GET /tickets/{ticket_id}?user_id=1`

Return `200 OK` with the ticket wrapped as `{"ticket": ...}`, using the ticket shape above. Return `404 Not Found` if the ticket does not exist or its `user_id` does not match.

### Create a ticket

`POST /tickets`

Request:

```json
{
  "user_id": 1,
  "category": "Billing & Payments",
  "subject": "Duplicate charge",
  "description": "I was charged twice for my order."
}
```

Return `201 Created` with the created ticket using the ticket shape above, wrapped as `{"ticket": ...}`. The backend must confirm that `user_id` refers to an existing user.

### Update ticket status

`PATCH /tickets/{ticket_id}?user_id=1`

Request:

```json
{
  "status": "In Progress"
}
```

Allowed status values: `Open`, `In Progress`, and `Resolved`. Return the updated ticket wrapped as `{"ticket": ...}`. Return `404 Not Found` if the ticket does not exist or its `user_id` does not match.

### Add a ticket message

`POST /tickets/{ticket_id}/messages`

Request:

```json
{
  "user_id": 1,
  "message": "I have attached the order details."
}
```

Return `201 Created` with the updated ticket wrapped as `{"ticket": ...}`. The message should include `id`, `message`, `author_name`, and `created_at` when returned in the ticket's `messages` array. Return `404 Not Found` if the ticket does not exist or its `user_id` does not match.

### Errors and validation

Use normal HTTP status codes: `200` for successful reads/updates, `201` for created records, `404` for a missing ticket, `409` for an already-registered email if appropriate, and `422` for invalid request data. Return a useful JSON `detail` message for errors; FastAPI's standard validation error response is also supported by the frontend.

## 5. User IDs and authentication scope

After successful registration or login, the frontend stores the returned user's `id` and sends it as `user_id` on ticket requests: as a query parameter for `GET` and `PATCH`, and in the JSON body for `POST`. The backend uses it to associate tickets with users and to return only that user's tickets.

This is the agreed classroom-project contract and does not add JWTs or protected routes, in keeping with the project brief. A client-supplied `user_id` is not proof of identity and can be changed by a user; this approach is only suitable for the course demonstration, not a real service.

## 6. Auth routes and bcrypt

Put registration and login endpoint functions in `backend/app/auth.py`. For this project, keep the small bcrypt hash and verify helper functions in that same file; a separate `core/security.py` module is not needed.

- `hash_password(plain_password)` returns the bcrypt hash to store.
- `verify_password(plain_password, stored_hash)` returns whether the password matches.

The registration route checks for an existing email, hashes the password, then saves the user. The login route looks up the user by email and verifies the submitted password against the stored hash. The `User` SQLAlchemy model in `backend/app/models/__init__.py` should store a `password_hash` column, never a plain-text password. Auth request and response schemas belong in `backend/app/schemas/__init__.py`; response schemas must not include either the password or its hash.

`auth.py` handles account-related HTTP requests. `main.py` is the application entry point and should register the auth router. Keeping the feature module directly under `app/` avoids an extra folder level. If the auth code becomes larger later, the team can extract the bcrypt helpers into a separate module then.

## 7. Ticket routes

Put all ticket-related endpoint functions in `backend/app/ticket.py`. This includes the endpoints for:

- `GET /tickets` — list the current user's tickets.
- `GET /tickets/{ticket_id}` — get one ticket and its messages.
- `POST /tickets` — create a ticket.
- `PATCH /tickets/{ticket_id}` — update its status.
- `POST /tickets/{ticket_id}/messages` — add a message.

The file defines a ticket `APIRouter`; `main.py` registers it with the app. Follow the request and response shapes in the API contract above. Keep database table definitions in `backend/app/models/__init__.py`, request/response validation in `backend/app/schemas/__init__.py`, and connection/session setup in `backend/app/db/__init__.py`; `ticket.py` coordinates those pieces to handle each request.

The backend contributor should add one handler for each of the five routes listed above. For example, the list handler reads the `user_id` query parameter, queries only that user's tickets, and returns the agreed ticket fields. The create handler validates the JSON body, checks that the user exists, saves the new ticket, and returns the saved ticket. Test each handler in `/docs` before connecting it to the frontend.

## 8. Database files and relationships

For the customer-support project, the brief suggests these tables:

- `users`
- `tickets`
- `ticket_categories`
- `ticket_messages`

Put the database code in these exact files:

- `backend/app/db/__init__.py`: read the database URL from configuration, create the SQLAlchemy engine and session factory, define the SQLAlchemy `Base`, and provide a `get_db` dependency that opens and closes a session for each request.
- `backend/app/models/__init__.py`: define the four SQLAlchemy table classes: `User`, `Ticket`, `TicketCategory`, and `TicketMessage`. Each table should have a primary key. Use foreign keys for relationships.
- `backend/app/schemas/__init__.py`: define Pydantic classes for API inputs and outputs, such as user registration/login, user response, ticket creation/response, status update, and message creation/response. These are validation/JSON shapes, not database tables.

Use these relationships:

- One `User` can own many `Ticket` records; each ticket has one `user_id`.
- One `TicketCategory` can be used by many tickets; each ticket has one `category_id`.
- One `Ticket` can have many `TicketMessage` records; each message has one `ticket_id`.
- A message can refer to its author with `user_id` if the team records message authors.

The registration route hashes the password before saving it in the user's `password_hash` column. Never store plain-text passwords. The ticket API uses `user_id` as described in the contract; this association is for the course demonstration and is not secure authentication.

The backend contributor should set up the MySQL database named in `backend/.env.example`, implement the engine and session in `backend/app/db/__init__.py`, define models and schemas in the named files, then test that creating a ticket persists it and that a later API request can retrieve it.

## 9. Running and testing locally

Follow the setup commands in `README.md`. In brief, run the FastAPI backend at `http://localhost:8000` and the frontend at `http://localhost:5500` in separate terminals. Open `http://localhost:8000/docs` to inspect and manually test the API. If the browser blocks frontend requests, configure FastAPI CORS for the local frontend origin.

Test a feature at both levels:

- **API:** request and response shape, validation, status codes, and MySQL persistence.
- **Full stack:** submit or update data in the browser, refresh the page, and confirm the expected data is still present.
