# US-21 — Registration deadline

- **Status:** In scope (MVP)
- **Journey step:** 3. Fill in event details
- **Source story:** US-21
- **Dependencies:** US-07

## User story

> As an organiser, I want to set an application or registration deadline, so that students know how long they have to act.

## Description

Set an application or registration deadline. The deadline is not after the event start (A-10). After it passes, the event stays in the catalog until it starts, and its details page shows that registration is closed (D-13).

## Acceptance criteria

- **Given** an organiser sets a supported application or registration deadline, **when** the event is published, **then** students can see that deadline.
- **Given** a supplied deadline is invalid, **when** publication is attempted, **then** publication is blocked and the deadline is identified for correction.
- **Given** the registration deadline of an upcoming event has passed, **when** a student opens the event, **then** the page shows that registration is closed, offers no Google Form action, and the event is still listed in the catalog.
