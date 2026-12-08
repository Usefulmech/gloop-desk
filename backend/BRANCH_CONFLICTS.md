# Feedback on `section/abd-backend`

## What was reviewed

The local `main` branch was compared with `origin/section/abd-backend` at
`8720a4a` (`feat: created backend (register/login)`). The branch was based on
`0b3fabf`, before the backend already present on `main`.

## Conflicts and regressions found

- **Application imports would fail.** The branch changed the app to imports
  such as `from db import ...`, but the documented launch command runs
  `uvicorn app.main:app --reload --app-dir backend`. Those flat modules are
  under `backend/app`, not at the import root. The route annotations also use
  `Session` without importing it.
- **Database configuration was inconsistent.** `backend/app/db.py` hardcoded a
  SQLite URL while `main.py` declared a separate MySQL URL that was never used.
  This bypassed `backend/.env.example` and added `test_ticketing.db` to the
  branch.
- **The API did not match the frontend contract.** The branch used `/register`
  and `/login` instead of `/auth/register` and `/auth/login`, returned a
  predictable `user_id_<id>` string instead of the agreed user response,
  expected `category_id` where the UI sends a category name, and used a
  different ticket status URL.
- **Ticket ownership was not consistently checked.** Ticket reads and message
  creation did not verify that the supplied user owned the ticket.
- **Existing behavior and package structure were removed.** The branch omitted
  category creation and ticket deletion and deleted package `__init__.py`
  files. It also introduced flat `db.py`, `models.py`, and `schema.py` beside
  the existing package directories, creating competing implementations.

## Resolution applied

- Kept the existing package-based models, schemas, password helpers, and
  database setup rather than merging duplicate flat modules or the generated
  SQLite database.
- Aligned the API with the documented frontend contract: wrapped auth/ticket
  responses, name-based registration, category names, user-scoped ticket
  reads and updates, and messages attributed to the supplied user.
- Kept compatibility aliases for the old auth URLs and `/tickets/{id}/status`.
- Made database configuration use `DATABASE_URL` from `backend/.env`, with a
  clear startup error when it is missing; SQLite remains usable when explicitly
  selected for local tests.
- Preserved category creation and ticket deletion.

The branch was merged and reconciled locally on `main`; nothing was pushed.
GitHub PR status could not be checked because the local `gh` CLI was not
authenticated.

## Verification

API smoke tests passed using a temporary SQLite database. They covered auth
registration/login and aliases, duplicate registration, category and ticket
creation, list/detail ownership checks, status updates, messages, and deletion.
`python -m compileall -q backend\app` and `git diff --check` also passed. MySQL
was not tested because no local `backend/.env` credentials are configured.
