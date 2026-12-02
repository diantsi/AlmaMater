# US-17c — Expected duration

- **Status:** In scope (MVP)
- **Journey step:** 3. Fill in event details
- **Source story:** US-17
- **Dependencies:** US-07

## User story

> As an organiser, I want to specify the expected duration, so that students can assess the time commitment.

## Description

Specify the expected duration in whole minutes, from 1 up to the largest supported value, 2147483647 (D-12).

## Acceptance criteria

- **Given** an organiser supplies a valid positive duration, **when** the event is published, **then** the duration appears accurately in the details.
- **Given** a supplied duration is zero, negative, not a whole number, or above the largest supported value, **when** publication is attempted, **then** the value is rejected.
