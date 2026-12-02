# US-02 — Organisation dashboard

- **Status:** In scope (MVP)
- **Journey step:** 1. Sign in
- **Source story:** US-02
- **Dependencies:** US-01, US-03

## User story

> As an organiser, I want to land on my organisation’s dashboard after signing in, so that I can reach event creation without searching for it.

## Description

Land on the organisation dashboard, which lists the organisation’s own upcoming events with edit and cancel actions and offers event creation (D-11). Cancelled and past events are not listed (US-04 stays out of scope).

## Acceptance criteria

- **Given** an authenticated organiser is linked to an organisation, **when** sign-in completes, **then** the organiser lands on that organisation’s dashboard, unless a specific page such as a shared event link was requested.
- **Given** a user is not linked to an organisation, **when** sign-in completes, **then** the platform does not present that user with another organisation’s dashboard.
