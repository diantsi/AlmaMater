# DOX framework

- DOX is highly performant AGENTS.md hierarchy installed here
- Agent must follow DOX instructions across any edits

## Project

- AlmaMater is a members-only event catalog for NaUKMA. Student organisations publish structured events through their registered Office 365 address. Signed-in students browse and filter them, follow an external participation route, and can subscribe to change and cancellation emails
- Stack: React + Vite (JavaScript) → FastAPI + SQLAlchemy + Alembic → PostgreSQL, run locally with Docker Compose (ADR-001…007)
- Current state: walking skeleton (`GET /api/health`), Office 365 sign-in with server-side sessions and CSRF (`/api/auth/*`, migration `0003`), and the members-only catalog API for organisations, topics, faculties and events, including event create/update/cancel by the owning organisation, event subscriptions (migration `0004`), and change/cancellation emails sent by the `worker` service through Microsoft Graph (`MAIL_DRY_RUN=true` logs them instead). The frontend, styled after the AlmaMater HTML design references, has a public landing page at `/`, the `/events` catalog (default member route), catalog filters kept in the URL, the `/events/:eventId` details page with edit (`/events/:eventId/edit`) and cancel for the owning organisation and an email-updates subscribe/unsubscribe toggle, and a `/events/new` form for every event field with a publication confirmation and copyable share link, behind Office 365 sign-in: a `401` redirects to the `/login` page and back after sign-in, `/sign-in` shows sign-in errors, mutations send the CSRF token, and only organisers see event creation and their `/organisation` dashboard (see `frontend/AGENTS.md`)

## Core Contract

- AGENTS.md files are binding work contracts for their subtrees
- Work products, source materials, instructions, records, assets, and durable docs must stay understandable from the nearest applicable AGENTS.md plus every parent AGENTS.md above it

## Read Before Editing

1. Read the root AGENTS.md
2. Identify every file or folder you expect to touch
3. Walk from the repository root to each target path
4. Read every AGENTS.md found along each route
5. If a parent AGENTS.md lists a child AGENTS.md whose scope contains the path, read that child and continue from there
6. Use the nearest AGENTS.md as the local contract and parent docs for repo-wide rules
7. If docs conflict, the closer doc controls local work details, but no child doc may weaken DOX

Do not rely on memory. Re-read the applicable DOX chain in the current session before editing.

## Update After Editing

Every meaningful change requires a DOX pass before the task is done.

Update the closest owning AGENTS.md when a change affects:

- purpose, scope, ownership, or responsibilities
- durable structure, contracts, workflows, or operating rules
- required inputs, outputs, permissions, constraints, side effects, or artifacts
- user preferences about behavior, communication, process, organization, or quality
- AGENTS.md creation, deletion, move, rename, or index contents

Update parent docs when parent-level structure, ownership, workflow, or child index changes. Update child docs when parent changes alter local rules. Remove stale or contradictory text immediately. Small edits that do not change behavior or contracts may leave docs unchanged, but the DOX pass still must happen.

## Hierarchy

- Root AGENTS.md is the DOX rail: project-wide instructions, global preferences, durable workflow rules, and the top-level Child DOX Index
- Child AGENTS.md files own domain-specific instructions and their own Child DOX Index
- Each parent explains what its direct children cover and what stays owned by the parent
- The closer a doc is to the work, the more specific and practical it must be

## Child Doc Shape

- Create a child AGENTS.md when a folder becomes a durable boundary with its own purpose, rules, responsibilities, workflow, materials, or quality standards
- Work Guidance must reflect the current standards of the project or user instructions; if there are no specific standards or instructions yet, leave it empty
- Verification must reflect an existing check; if no verification framework exists yet, leave it empty and update it when one exists

Default section order:
- Purpose
- Ownership
- Local Contracts
- Work Guidance
- Verification
- Child DOX Index

## Style

- Keep docs concise, current, and operational
- Document stable contracts, not diary entries
- Put broad rules in parent docs and concrete details in child docs
- Prefer direct bullets with explicit names
- Do not duplicate rules across many files unless each scope needs a local version
- Delete stale notes instead of explaining history
- Trim obvious statements, repeated rules, misplaced detail, and warnings for risks that no longer exist

## Closeout

1. Re-check changed paths against the DOX chain
2. Update nearest owning docs and any affected parents or children
3. Refresh every affected Child DOX Index
4. Remove stale or contradictory text
5. Run existing verification when relevant
6. Report any docs intentionally left unchanged and why

## User Preferences

When the user requests a durable behavior change, record it here or in the relevant child AGENTS.md.

Current repo-wide rules:
- After work is done in worktrees - merge worktree branch into main locally (`git merge`); do NOT push worktree branches to remote; Delete worktree after successful merge;
- If needed DTO model - create pydantic schema in separate schemas.py file related to working module
- Never add anything to `__init__.py`. Use full-path imports.
- Run executive commands (servers, Docker, migrations, tests, linters) only via `make` targets in the root `Makefile`; if a target is missing, add it first. Conventions and target list: `docs/commands.md`

## Quick Commands

Prerequisites: Docker with Compose v2 and GNU `make`. Full target list: `docs/commands.md`.

- `make up`: build and start `frontend`, `backend`, `db`, `migrate`, `worker` (creates `.env` from `.env.example`); UI at http://localhost:5173, API docs at http://localhost:8000/docs
- `make frontend-up`: start only the frontend dev server for UI work (no backend)
- `make check`: run Ruff, ESLint, TypeScript `checkJs`, backend pytest, frontend Vitest, API smoke test and frontend production build; the stack must be started with `make up` first
- `make test-all`: every automated test (backend pytest, then frontend Vitest); `make test args="-k health"` / `make frontend-test`: one side only. Strategy and results: `docs/testing-strategy.md`, `docs/testing-report.md`
- `make migrate` / `make migration name=<slug> rev=<id>`: apply / create Alembic migrations
- `make seed [file=<path>]`: apply one seed file (default `backend/seed/data.json`): organisations, topics, faculties, organiser `accounts`, events; the default file holds mock dev data: the six team organiser accounts and one event per account; listed accounts are pre-registered as users, so every event is inserted without signing in first
- `make switch-org email=<all|email>`: dev-only switch of the team accounts listed in `accounts` of `backend/seed/data.json` between organiser and plain member
- `make mail-login`: sign the team mailbox that sends notification emails in once, then set `MAIL_DRY_RUN=false`
- `make logs service=<name>`, `make down`, `make help`

## Engineering Prohibitions

- Do not invent entity fields, enum values, routes, status codes or error codes; take them from `docs/api-contracts.md` and `docs/database-schema.md`. If a contract is missing or conflicts with requirements, stop and report it
- Do not invent seed data (organisations, registered addresses, topics, faculties)
- Do not implement features outside the MVP scope in `docs/requirements.md` (no drafts, moderation, RSVP, reminders, social posting)
- Do not enforce authorisation only in the UI; the backend checks session and organisation on every request. Never trust a client-supplied organisation, email or role
- Do not expose event data without a member session; only `auth/login`, `auth/callback` and `health` are anonymous
- Do not run `docker`, `uvicorn`, `alembic`, `npm` or `pytest` directly; use `make`
- Do not add code to `__init__.py` or create them; use full-path imports
- Do not commit `.env`, secrets or real credentials; do not add paid external services
- Do not change one contract file without the other (`api-contracts.md` ↔ `database-schema.md`)

## Project Docs

`docs/` is the source of truth for scope, business context and technical contracts; its rules live in `docs/AGENTS.md`.

- Read `docs/AGENTS.md` and the docs it routes to when the user's question requires extensive knowledge of the project as a whole, including the business perspective
- Read them before implementing or changing API routes, schemas, models, migrations or API-calling frontend code
- Technology decisions: `raw_research_output/adr/`
- `raw_research_output/` (except `adr/`) and `prompts/` are historical inputs; read them only when the user asks or a doc links to them for a specific decision

## Child DOX Index

- `docs/AGENTS.md` — requirements, user stories, requirement analysis, API contract, data model; when and how to read and maintain them
- `backend/AGENTS.md` — FastAPI app, Office 365 auth and sessions, catalog modules and event create/update/cancel, subscriptions and the notification worker, SQLAlchemy/DB setup, Alembic migrations, seeder, pytest
- `frontend/AGENTS.md` — React + Vite client, design system and shared header/footer, React Router pages (landing, sign-in, organisation dashboard, event catalog with filters and organisation dashboard, event details with edit, cancel and email-updates subscription, create-event form with publication confirmation), auth context, `/api` modules and proxy

Owned by root (no child AGENTS.md):

- `README.md` — product showcase: about (problem, primary users), final MVP features by user story and what was deferred, repository map, "Run Locally" (required tools and versions, step-by-step setup from a fresh clone, troubleshooting), live scenario, team; keep the tool versions in step with the Dockerfiles and `compose.yaml`; early discovery texts live in `docs/product-discovery.md`
- `CLAUDE.md` — pointer to this file
- `Makefile` — single entry point for executive commands (see `docs/commands.md`)
- `compose.yaml` — local stack (`frontend`, `backend`, `db`, `migrate`, `worker`; volumes `db-data`, `mail-cache`); service layout documented in `docs/commands.md` §3
- `.env.example` — local-only placeholder config (Postgres, `DB_PORT`, `FRONTEND_PORT`, `BACKEND_PORT`, `OIDC_*` app registration with an empty secret, `SESSION_SECRET`, `SESSION_MAX_AGE_DAYS`, `SESSION_IDLE_DAYS`, `COOKIE_SECURE`, `APP_PUBLIC_URL`, `MAIL_DRY_RUN`); `compose.yaml` refuses to start without `SESSION_SECRET`; `make up` copies it to the git-ignored `.env` only when `.env` is missing, so add new keys to an existing `.env` by hand
- `raw_research_output/adr/` — ADR-001…007 (repo structure, UI, backend, data storage, auth, local runtime, event notifications)
- `raw_research_output/p2/`, `raw_research_output/p3/` — historical practice outputs (audience analysis, VPC, critical analysis, user journey, story map, scope, MVP refinement, acceptance criteria)
- `prompts/` — prompts for practice outputs 2.1–4.4, the walking skeleton (`4.5_scaffolding_skeleton.md`), frontend feature iterations (`5.1_frontend_iteration_1.md`, `5.2_frontend_iteration_2.md`, plan for iterations 3–8 in `5.5_frontend_iterations_plan.md`), Practice 5 guardrail fixes (`5.2_fixing_and_refactoring.md`), the AI code review (`5.4_ai_code_review.md`), the testing strategy (`6.1_testing_strategy.md`), test generation (`6.2_test_generation.md`), the testing audit (`testing-audit-prompt.md`) and the user story compliance audit (`7.1_user_story_audit.md`)

## Walking Skeleton Contract

The initial application skeleton must establish a working connection between the frontend, backend, and database without implementing business features.

### Required components
- Frontend application with a placeholder homepage showing the project name and planned MVP screens.
- Backend application exposing `GET /api/health` with HTTP 200 on success.
- Database connection configured and verified through an initial migration or connection check.
- Root `Makefile` providing commands for local startup, shutdown, migrations, and verification.
- Root `README.md` documenting startup in no more than two commands.

### Implementation rules
- Follow approved ADRs in `raw_research_output/adr/`.
- Read the applicable documents in `docs/` before creating models, schemas, or API endpoints.
- Do not implement business logic, authentication flows, or CRUD operations unless explicitly required for skeleton verification.
- Do not invent entity fields or API contracts.
- Keep the skeleton minimal and suitable for local development.
- Use only root Makefile targets to execute servers, Docker, migrations, tests, and linters.
- Do not introduce paid external services.
- Do not commit secrets or local environment files.
- Update the applicable DOX documentation after structural changes.

### Acceptance criteria
- Frontend starts and renders the placeholder homepage.
- Backend starts and responds to `GET /api/health`.
- Database connection succeeds.
- Frontend successfully communicates with the backend.
- The complete application starts locally using no more than two documented commands.
- All required checks can be executed through Makefile targets.

### Verification

- `make up`, then `make check`: Ruff backend lint, ESLint frontend lint, TypeScript `checkJs`, backend pytest (health, DB connection, Alembic migrations, auth and sessions, catalog, event create/update/cancel, subscriptions, notification outbox and worker), frontend Vitest (event form logic, Kyiv time conversion, registration-closed status), frontend proxy smoke check and Vite production build