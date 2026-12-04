# AlmaMater

A members-only event catalog for NaUKMA: student organisations publish structured events, students find them and follow the organiser's own participation route.

## Contents

- [About](#about)
- [Final MVP](#final-mvp)
- [Repository Map](#repository-map)
- [Run Locally](#run-locally)
  - [1. Install the tools](#1-install-the-tools)
  - [2. Get the code and the config](#2-get-the-code-and-the-config)
  - [3. Build, start and load data](#3-build-start-and-load-data)
  - [4. Open the app](#4-open-the-app)
  - [5. Verify, stop, reset](#5-verify-stop-reset)
  - [Notification emails](#notification-emails)
- [Try the Scenario Live](#try-the-scenario-live)
- [Team](#team)

## About

NaUKMA students hear about events, clubs and opportunities through a dozen channels: Telegram and Instagram pages, cohort chats, email, word of mouth. Announcements arrive incomplete or too late, often after the registration deadline. Student organisations face the reverse problem: their posts reach only their own followers and quickly sink in the feed.

AlmaMater gives both sides one place. The **primary users** are NaUKMA students looking for events that fit their interests and schedule, and the **content publishers** are student organisations, each signing in with its registered Office 365 address. Everyone signs in with a `@ukma.edu.ua` account, so listings and contact details stay inside the university. The product covers discovering and evaluating events; registration itself stays where organisers already run it (a Google Form, direct contact or open attendance).

## Final MVP

All 39 MVP user stories are implemented ([audit](docs/user-story-audit.md), [story catalogue](docs/user-stories/README.md)).

| Area | What works | Stories |
|---|---|---|
| Sign-in and access | Office 365 sign-in for `@ukma.edu.ua` accounts only; server-side sessions, CSRF on every change. A signed-out visitor sees no event content and is sent to `/login`, then back to the requested page, so shared links work after sign-in | US-01, US-55a, US-55b |
| Organisation dashboard | A registered organisation address lands on `/organisation` with its upcoming events, a create action and edit/cancel per event; events are always attributed to the signed-in organisation, never to a client-supplied one | US-02, US-03, US-07 |
| Event publishing | One `/events/new` form for every field: title, description, date and start time, speaker, topic, faculty, audience, newcomers welcome, format with venue or meeting link, duration, registration deadline. Required fields are marked; all errors are listed together and entered values are kept | US-12a–c, US-13, US-15a–b, US-16a–b, US-17a–c, US-21, US-36 |
| Participation method | Google Form, direct contact or open attendance, showing only the fields of the chosen method | US-25, US-26 |
| Publication | Publishing goes live at once and shows a confirmation with a copyable share link | US-39, US-41, US-43 |
| Edit and cancel | The owning organisation edits an event at the same URL or cancels it; a cancelled or past event stays readable at its link but leaves the catalog | US-44a, US-44b, US-47 |
| Catalog | `/events` lists upcoming events by start time, with multi-select topic, faculty and organisation filters and a date range, all kept in the URL | US-49, US-50a–d |
| Event details | `/events/:eventId` shows every supplied field and the participation route; after the registration deadline it marks registration as closed | US-21, US-51, US-52a–c |
| Email updates | Members subscribe to an event and get an email when its date, time, format, venue, link or participation method changes, or when it is cancelled | US-45a–c |

**Deferred from the initial plan.** The first concept also had profiles, team search, in-app applications and RSVP, chat, comments, reviews, recommendations, a map, check-ins and calendar integration. After the critical analysis the team narrowed the MVP to "an organisation publishes, a student finds" ([product discovery](docs/product-discovery.md)). Later decisions also left out drafts, listing previews, moderation, reminders and automatic posting to social channels ([scope](docs/requirements.md#3-scope)). Two plan changes went the other way: the catalog became members-only, and email updates moved into the MVP. The organisation register, topics and faculties are mock data for now.

## Repository Map

| Path | Contents |
|---|---|
| [`frontend/`](frontend/) | React + Vite client: pages in `src/pages/`, components in `src/components/`, API calls in `src/api/`, form and time logic with Vitest tests in `src/lib/` ([contract](frontend/AGENTS.md)) |
| [`backend/`](backend/) | FastAPI + SQLAlchemy server: one module per area in `app/` (`auth`, `events`, `notifications`, `organisations`, `dictionaries`), Alembic migrations, the seeder with mock data in `seed/data.json`, pytest suite in `tests/` ([contract](backend/AGENTS.md)) |
| [`docs/`](docs/) | Requirements and technical contracts ([index](docs/AGENTS.md)) |
| ↳ [`requirements.md`](docs/requirements.md), [`user-stories/`](docs/user-stories/) | User journey, story map, MVP scope; one file per user story with acceptance criteria |
| ↳ [`analysis/requirements-digest.md`](docs/analysis/requirements-digest.md) | Requirements analysis and product-owner decisions |
| ↳ [`api-contracts.md`](docs/api-contracts.md), [`database-schema.md`](docs/database-schema.md) | HTTP API contract and data model |
| ↳ [`testing-strategy.md`](docs/testing-strategy.md), [`testing-report.md`](docs/testing-report.md), [`user-story-audit.md`](docs/user-story-audit.md) | Testing approach, results and the user story compliance audit |
| ↳ [`product-discovery.md`](docs/product-discovery.md) | Initial hypothesis, personas, Value Proposition Canvas, critical analysis |
| ↳ [`commands.md`](docs/commands.md) | Every `make` target |
| [`raw_research_output/adr/`](raw_research_output/adr/) | Architecture decisions ADR-001…007: repository, UI, backend, storage, authentication, local runtime, notifications |
| [`raw_research_output/p2/`](raw_research_output/p2/), [`p3/`](raw_research_output/p3/) | Raw practice outputs: audience analysis, VPC, critical analysis, user journey, story map, scope |
| [`prompts/`](prompts/) | Prompts used with AI at each stage, from audience analysis to the final audit |
| [`Makefile`](Makefile), [`compose.yaml`](compose.yaml), [`.env.example`](.env.example) | Single entry point for commands, the local Docker stack, placeholder config |
| [`AGENTS.md`](AGENTS.md) | Working rules for AI agents and contributors (DOX) |

## Run Locally

Short version, once the tools below are installed:

```sh
make up      # creates .env from .env.example if missing, builds and starts frontend, backend, db, migrate, worker
make check   # runs Ruff, ESLint, type checking, backend and frontend tests, smoke test and frontend build
```

### 1. Install the tools

| Tool | Version | Notes |
|---|---|---|
| Git | any recent | To clone the repository |
| Docker with Docker Compose v2 | Compose 2.13 or newer (checked with Docker 29.8, Compose 5.6) | Docker Desktop on macOS and Windows, Docker Engine + Compose plugin on Linux. Check with `docker compose version` |
| GNU Make | 3.81 or newer | Preinstalled on macOS with the Xcode Command Line Tools (`xcode-select --install`); `sudo apt install make` on Debian/Ubuntu. On Windows run everything inside WSL 2 |

Node.js, Python and PostgreSQL are **not** needed on your machine: they run in containers with pinned versions (Node.js 20.18.1, Python 3.12.8, PostgreSQL 16.6), and dependencies are installed while the images build from `frontend/package-lock.json` and `backend/pyproject.toml`. Every command goes through `make`; you never call `npm`, `pip` or `docker compose` directly.

### 2. Get the code and the config

```sh
git clone https://github.com/diantsi/AlmaMater
cd AlmaMater
```

All configuration lives in `.env`, which `make up` creates from [`.env.example`](.env.example) on the first run. The example lists every variable and port with safe local placeholders. Before the first run, change these in `.env` if needed:

- `OIDC_CLIENT_SECRET`: the only secret. Ask the team for it privately and put it only into `.env` (never commit `.env`). Without it the landing page opens but Office 365 sign-in fails.
- `FRONTEND_PORT` (5173), `BACKEND_PORT` (8000), `DB_PORT` (5432): change one if it is already taken on your machine. Sign-in only works on port 5173, because that callback URL is the one registered for the app.

### 3. Build, start and load data

```sh
make up      # first run builds the images and installs dependencies: a few minutes
make ps      # db, backend, frontend and worker are "Up"; the one-off migrate job shows "Exited (0)"
make seed    # mock organisations, topics, faculties and the team's organiser accounts
```

### 4. Open the app

- UI: http://localhost:5173. Sign in with a `@ukma.edu.ua` account. An account listed under `accounts` in [`backend/seed/data.json`](backend/seed/data.json) lands on its organisation dashboard; any other university account is a plain member.
- Each organiser account has one mock event; `make seed` pre-registers the accounts, so all events are inserted without signing in first.
- API docs (Swagger UI): http://localhost:8000/docs.

### 5. Verify, stop, reset

```sh
make check      # every linter, test, smoke check and the production build; the stack must be up
make down       # stop the stack, keep the database
make db-reset   # DESTRUCTIVE: wipe the database and the mailbox sign-in, then start again with fresh migrations
```

`make switch-org email=<all|email>` turns the team's accounts into plain members and back, `make logs service=<name>` follows one service's log, and `make help` lists every target ([`docs/commands.md`](docs/commands.md)).

**Troubleshooting.** `set SESSION_SECRET in .env` means `.env` was created by hand without it: delete `.env` and run `make up` again. "port is already allocated" means another program uses a port: change it in `.env` (step 2). If the UI shows errors right after `make up`, wait until `make ps` shows the `migrate` job finished, or read `make logs service=backend`.

### Notification emails

Notification emails are sent by the `worker` service. By default (`MAIL_DRY_RUN=true`) nothing is sent and each email is printed to `make logs service=worker`. To send real emails from a team Office 365 mailbox, run `make mail-login` once, enter the printed code as that mailbox, then set `MAIL_DRY_RUN=false` in `.env` and run `make up`.

## Try the Scenario Live

Scenario: an organisation publishes an event and it appears in the catalog.

1. Start the stack and load mock data: `make up`, then `make seed`.
2. Open http://localhost:5173 and sign in with an organiser account from `accounts` in `backend/seed/data.json`. You land on the organisation dashboard (`/organisation`).
3. Click **Створити подію** (Create event), fill in the required fields with a future start time, choose a format and participation method, then click **Опублікувати** (Publish).
4. Check the confirmation and copy the share link, then open the catalog (`/events`): the new event card shows its title, start time, organisation and format.
5. Open the event to edit or cancel it. Signed in as a plain member (`make switch-org email=<email>`), subscribe to its updates and watch the email in `make logs service=worker` after the organiser changes the venue.

To see validation, submit the form with empty fields, a non-`https://` link or a duration of `0`: errors appear under the inputs and in the summary at the top.

## Team

- Diana Tsisaruk — Product Manager, Frontend Developer
- Vika Romaniuk — UI/UX Designer, Frontend Developer
- Oleksandr Skoromnov — Backend Developer: database, API endpoints, authentication
- Volodymyr Melnyk — Backend Developer: notifications, business logic
- Alona Dmytrokhina — QA Engineer: automated tests
- Dariia Shyn — QA Engineer: manual testing, bug fixing
