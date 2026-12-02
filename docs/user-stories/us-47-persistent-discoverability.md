# US-47 — Persistent discoverability

- **Status:** In scope (MVP)
- **Journey step:** 6. Success
- **Source story:** US-47
- **Dependencies:** US-39

## User story

> As an organiser, I want the event to remain discoverable until it starts, so that students can find it after the initial announcement.

## Description

Keep an event discoverable in the catalog until its start date and time (A-13); it leaves the catalog at that moment. A passed registration deadline does not remove it (D-13).

## Acceptance criteria

- **Given** an event is published, active, and scheduled for a future date, **when** a student visits the catalog before its start time, **then** the event remains discoverable.
- **Given** an event is unpublished or cancelled, **when** a student browses active upcoming events, **then** it is not presented as available to attend.
