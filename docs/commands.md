# AlmaMater — Running Commands via `make`

**Related:** [`../Makefile`](../Makefile), [ADR-006 — Docker Compose for local execution](../raw_research_output/adr/006-local-runtime-and-scope.md)

## 1. Rule

All executive commands — starting/stopping the stack, running servers, migrations, tests, linters, formatters, database
resets — are run through `make` targets defined in the root `Makefile`.

- Run `make <target>` instead of calling `docker compose`, `uvicorn`, `alembic`, `npm`, `pytest` etc. directly
- If the needed target does not exist, add it to the `Makefile` first, then run it through `make`
- Every target is listed in §3 of this file; keep the table and the `Makefile` in sync
- Destructive targets (dropping volumes, resetting the database) must be clearly named (e.g. `db-reset`) and are run
  only after explicit user confirmation

Why: one entry point keeps local commands identical for every team member and agent, and hides Docker Compose service
names, env files and flags behind stable names.

## 2. Makefile conventions

- Declare every target in `.PHONY`
- Provide `make help` as the default goal, printing each target with a one-line description (`## description` comment
  after the target)
- Wrap Docker Compose in a single variable, e.g. `COMPOSE := docker compose`, so flags/files change in one place
- Commands that run inside containers use `$(COMPOSE) exec <service> …` or `$(COMPOSE) run --rm <service> …`; no
  host-only toolchain is assumed (ADR-006)
- Pass arguments through variables, e.g. `make migration name=add_events`, `make test args="-k events"`
- Keep recipes short; move complex logic to a script and call it from the target

## 3. Targets

Services live in the root `compose.yaml`: `frontend`, `backend`, `db`, `migrate` and `worker` (notification outbox
sender, US-45b/c, ADR-007; restarts unless stopped, keeps the mailbox sign-in in the `mail-cache` volume). `frontend` is published on localhost (`FRONTEND_PORT`, default
5173) and the browser app reaches the API through the Vite `/api` proxy. `backend` is also published on `127.0.0.1` only
(`BACKEND_PORT`, default 8000) for Swagger UI at `/docs` and direct API calls during development. `db` is
published on `127.0.0.1` only (`DB_PORT`, default 5432) for host DB clients (PyCharm, `psql`); containers still reach it at `db:5432`. Targets that need configuration depend on `.env`, which is copied from `.env.example` when missing.

| Target               | Action                                                                                                                                                                               | Status                            |
|----------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-----------------------------------|
| `help`               | List available targets (default goal)                                                                                                                                                | implemented                       |
| `up`                 | Build and start the stack (`frontend`, `backend`, `db`, `migrate`, `worker`) detached                                                                                                | implemented                       |
| `frontend-up`        | Build and start only `frontend` (Vite dev server) for UI work; `/api` calls fail without `backend`                                                                                   | implemented                       |
| `down`               | Stop the stack, keep the DB volume                                                                                                                                                   | implemented                       |
| `restart`            | `down` + `up`                                                                                                                                                                        | implemented                       |
| `logs`               | Follow logs; `service=<name>` to filter                                                                                                                                              | implemented                       |
| `ps`                 | Show service status, including the exited `migrate` job                                                                                                                              | implemented                       |
| `backend-shell`      | Shell inside the `backend` container                                                                                                                                                 | implemented                       |
| `migrate`            | Run `alembic upgrade head` via the `migrate` job                                                                                                                                     | implemented                       |
| `migration`          | Create an Alembic revision (autogenerate); requires `name=<slug>`, optional `rev=<id>` (e.g. `0003`) for the `<rev>_<slug>` naming                                                   | implemented                       |
| `seed`               | Apply one seed file in one transaction (default `backend/seed/data.json`; `file=<path>` relative to `backend/` overrides): upsert organisations, topics, faculties, apply each dev organiser account's `is_org` and pre-register it as a user (taken over by its first real sign-in), then insert events once (skipping, with a reason, events whose `organization_email` has no organisation or user) | implemented                       |
| `switch-org`         | **Dev only:** flip organiser rights of `email=all` (every entry in `accounts` of `backend/seed/data.json`) or `email=<listed address or bare login>`; other accounts are refused. An organiser becomes a plain member (organisation address renamed to `<email>.disabled`; organisation and events kept), anyone else becomes an organiser (disabled organisation re-enabled, or the account's `organization_name` created, `Test organisation (<local part>)` when it has none); optional `file=<path>` | implemented                       |
| `mail-login`         | Sign the team mailbox that sends notification emails in to Microsoft Graph once (prints a device code to enter at microsoft.com/devicelogin); the token cache stays in the `mail-cache` volume until `db-reset`. Then set `MAIL_DRY_RUN=false` in `.env` | implemented                       |
| `test`               | Run backend pytest against PostgreSQL; `args=` passed through                                                                                                                        | implemented                       |
| `frontend-test`      | Run frontend unit tests with Vitest in a fresh `frontend` container (image rebuilt first); `args=` passed to `vitest run`                                                            | implemented                       |
| `test-all`           | Run every automated test with one command: `test` (backend pytest; starts `db` + `migrate` if needed), then `frontend-test`                                                          | implemented                       |
| `backend-lint`       | Check Python code with Ruff; `args=` can be used for additional options such as `--fix`                                                                                              | implemented                       |
| `frontend-lint`      | Check JavaScript and React code with ESLint                                                                                                                                          | implemented                       |
| `frontend-typecheck` | Check JavaScript types with TypeScript (`checkJs`, `noEmit`)                                                                                                                         | implemented                       |
| `smoke`              | Call `/api/health` through the frontend proxy; stack must be up                                                                                                                      | implemented                       |
| `frontend-build`     | Production `vite build` in a fresh `frontend` container (image rebuilt first); output discarded, verification only                                                                   | implemented                       |
| `check`              | Run backend and frontend linters, frontend type checking, backend tests, frontend tests, API smoke test and frontend production build; requires the stack to be running              | implemented                       |
| `frontend-lock`      | Regenerate `frontend/package-lock.json` inside the container; empties the container-only `node_modules` first so the lock lists every platform's optional binaries (Rollup, esbuild) | implemented                       |
| `format`             | Run formatters                                                                                                                                                                       | planned (no formatter chosen yet) |
| `db-shell`           | Open `psql` in the `db` container                                                                                                                                                    | implemented                       |
| `db-reset`           | **Destructive:** drop the DB volume and re-run migrations                                                                                                                            | implemented                       |
