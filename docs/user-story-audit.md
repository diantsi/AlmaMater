# AlmaMater — User Story Compliance Audit

Date: 2026-12-02. Prompt: `prompts/7.1_user_story_audit.md`. Code was not changed during the audit (fixes made afterwards are listed in §7.1).

Path abbreviations: `app/…` = `backend/app/…`, `tests/…` = `backend/tests/…`, `src/…` = `frontend/src/…`. "FE test" = Vitest in `frontend/src/lib/*.test.js`; the project has no component (DOM) tests, so page behaviour is confirmed only by code reading and manual checks. Ukrainian UI strings are quoted as they appear, with an English gloss.

Actual check run: `make up`, then `make check`, exit code 0. Ruff: "All checks passed!". ESLint and `tsc` (checkJs) passed with no errors. Pytest: **196 passed**, 1 DeprecationWarning from starlette. Vitest: **64 passed** (`eventForm.test.js` 45, `kyivTime.test.js` 19). Smoke `/api/health`: `{"status":"ok","service":"almamater-api"}`. `vite build` succeeded.

## 1. Summary

Stories: 39 (every file in the `requirements.md` §4 index exists, none extra). Acceptance criteria: 85.

| Status | Stories (by worst criterion) | Criteria |
|---|---|---|
| ✅ Implemented | 36 | 82 |
| ⚠️ Implemented differently | 3 (US-02, US-17c, US-45a) | 3 |
| 🟡 Partial | 0 | 0 |
| ❌ Not implemented | 0 | 0 |
| ❓ Cannot verify | 0 as the main status | 4 criteria carry an "e2e not verified" caveat: real Office 365 sign-in (US-01 AC1, US-55a AC1) and real email delivery (US-45b AC1, US-45c AC1) |

Most critical issues:

1. **`docs/testing-report.md` §2 marks as "Passed" what was not executed.** The row about real Office 365 sign-in itself says `OIDC_CLIENT_SECRET` is empty, so sign-in was not performed. The row about the catalog, create, edit, cancel and subscription in the UI says API tests "do not replace manual testing". Neither Office 365 sign-in nor the session-based UI scenarios were actually checked manually (see also `backend/todo-user-stories.md`, section "acceptance pending").
2. **An oversized duration leads to `500` instead of a rejection (US-17c AC2).** `durationMinutes` is only checked for `> 0`. A value above the PostgreSQL `INTEGER` limit (e.g. `3000000000`) passes validation and fails on INSERT. Concluded from code analysis, not reproduced by a run.
3. **Unsubscribing does not stop emails already queued (US-45a AC2).** The worker does not check whether the subscription still exists, so an email about a change saved before the unsubscribe still arrives. Retries last up to ~81 min.
4. **After sign-in the organiser lands on `/events`, not on the organisation dashboard (US-02 AC1).** Meanwhile the `/organisation` dashboard with a list of the organisation's events contradicts D-02/A-12 and `api-contracts.md` §3 ("there is no list of the organisation's events").
5. **English server texts reach the Ukrainian UI.** For example, `Start must be in the future.` appears under the field because the client does not check that the start is in the future. The same applies to `Unexpected server error.` and the CSRF message.

## 2. Compliance table

| US | Criterion | Status | Where in code | Test | Comment |
|---|---|---|---|---|---|
| US-01 | AC1: successful sign-in → session | ✅ | `app/auth/router.py:100-138`, `app/auth/service.py:45-58,87-100` | `tests/test_auth.py:143` | Sign-in verified with a fake IdP. Real Office 365 not checked (empty secret) |
| US-01 | AC2: failure → no session | ✅ | `app/auth/router.py:123-127`, `app/auth/router.py:53-56` | `tests/test_auth.py:206,214,248,256,266,289` | An error leads to `/sign-in?error=…`, no session row is created |
| US-02 | AC1: organiser lands on the dashboard | ⚠️ | `app/auth/service.py:16` (`DEFAULT_RETURN_TO="/events"`), `src/pages/EventsPage.jsx:91-93`, `src/pages/OrganisationPage.jsx:24-34` | — | Sign-in without `returnTo` opens `/events`: it shows the organisation name and "Створити подію" (Create event), while the `/organisation` dashboard itself is separate |
| US-02 | AC2: no organisation — no other organisation's dashboard | ✅ | `app/auth/router.py:142-151`, `src/pages/OrganisationPage.jsx:26-31`, `src/components/MemberHeader.jsx:45` | `tests/test_auth.py:301,317` | `organization: null`, `canPublish: false`, the page shows a "no access" message |
| US-03 | AC1: event belongs to the organiser's organisation | ✅ | `app/events/router.py:73-76`, `app/events/service.py:194-201` | `tests/test_events_write.py:287` | The session determines the organisation (C-02) |
| US-03 | AC2: no rights — publishing forbidden | ✅ | `app/events/router.py:74-75`, `app/events/schemas.py:88-89` (`organizationId` → 400) | `tests/test_events_write.py:299,144` | `403 ORGANIZATION_ACCESS_DENIED` |
| US-07 | AC1: "Create event" opens the form | ✅ | `src/components/Organizer.jsx:5-13`, `src/pages/CreateEventPage.jsx:29-93` | — | The button is in both the catalog and the dashboard |
| US-07 | AC2: no rights — access denied | ✅ | `src/pages/CreateEventPage.jsx:18-24`, backend `app/events/router.py:74-75` | `tests/test_events_write.py:299` | UI shows a "no access" message, API returns 403 (NFR-02) |
| US-12a | AC1: title and description shown exactly on the details page | ✅ | `src/pages/EventDetailsPage.jsx:217-219,259-262` (`white-space: pre-wrap`, `src/index.css:2850`) | `tests/test_events_write.py:59` (API) | Text is trimmed of surrounding whitespace (`app/events/service.py:67-69`) |
| US-12a | AC2: empty required field blocks publishing | ✅ | `src/lib/eventForm.js:112-123`, `app/events/service.py:99-104` | `tests/test_events_write.py:86`, FE `eventForm.test.js:146` | Errors are tied to specific fields |
| US-12b | AC1: date and time shown exactly in the list | ✅ | `src/components/EventCard.jsx:163`, `src/lib/kyivTime.js:53-56` | `src/lib/kyivTime.test.js` | Shown in Kyiv time |
| US-12b | AC2: invalid date/time blocks publishing | ✅ | `src/lib/eventForm.js:97`, `src/lib/kyivTime.js:67-88`, `app/events/service.py:117-121` | `tests/test_events_write.py:119` (past date), FE `eventForm.test.js:256` | Only the server rejects a time in the past, and its message is in English (§5) |
| US-12c | AC1: speaker name shown exactly on the details page | ✅ | `src/pages/EventDetailsPage.jsx:290-294` | API: `tests/test_events_write.py:59` (partial) | — |
| US-12c | AC2: empty field — no invented value and no blocking | ✅ | `src/lib/eventForm.js:37-43,142-149`, `src/pages/EventDetailsPage.jsx:290` | — | The field is not sent, `null` is not displayed |
| US-13 | AC1: required fields distinguishable from optional | ✅ | `src/components/Field.jsx:22-23,51-53`, `src/components/EventForm.jsx:46,160-161` | — (no DOM tests) | `*` + the text "(необов'язково)" (optional), so the distinction is not by colour alone |
| US-13 | AC2: a field optional under the current choice is not marked required | ✅ | `src/lib/eventForm.js:51-68`, `src/components/EventForm.jsx` (conditional render) | FE `eventForm.test.js:152` (partial) | Inactive conditional fields are hidden |
| US-15a | AC1: topic saved, shown, works in the filter | ✅ | `app/events/service.py:131-136,165-166`, `src/pages/EventDetailsPage.jsx:214`, `src/components/CatalogFilters.jsx:106` | `tests/test_events.py:58` | — |
| US-15a | AC2: topic not from the list rejected | ✅ | `app/events/service.py:135-136` | `tests/test_events_write.py:119` | `422`, `topicId` |
| US-15b | AC1: faculty saved, shown, works in the filter | ✅ | `app/events/service.py:167-168`, `src/pages/EventDetailsPage.jsx:295-299` | `tests/test_events.py:58` | Shown only on the details page; the catalog card has no faculty |
| US-15b | AC2: faculty not from the list rejected | ✅ | `app/events/service.py:135-136` | `tests/test_events_write.py:119` | — |
| US-16a | AC1: audience shown exactly on the details page | ✅ | `src/pages/EventDetailsPage.jsx:300-304` | — | — |
| US-16a | AC2: empty field — no invented value | ✅ | `src/pages/EventDetailsPage.jsx:300` | — | — |
| US-16b | AC1: newcomers choice shown exactly | ✅ | `src/lib/eventOptions.js:17-21`, `src/pages/EventDetailsPage.jsx:305-309` | — | "Не зазначено" (Not specified) → `null`, the row is hidden |
| US-16b | AC2: if the field is required and not chosen → blocking | ✅ (N/A) | — | — | Under D-01 the field is optional, so the criterion never applies (see §4.3) |
| US-17a | AC1: format shown exactly on the card | ✅ | `src/components/EventCard.jsx:143,211`, `src/lib/eventOptions.js:8` | — | "Офлайн" (Offline) in the form, "Очно" (In person) on the card (see §5) |
| US-17a | AC2: after a format change only the final one is shown | ✅ | `src/lib/eventForm.js:71-80,142-149`, `app/events/service.py:77-89` | `tests/test_events_write.py:184`, FE `eventForm.test.js:114` | — |
| US-17b | AC1: venue or link shown | ✅ | `src/pages/EventDetailsPage.jsx:274-289` | — | For a cancelled/past event the link is shown as text |
| US-17b | AC2: invalid link blocks publishing | ✅ | `src/lib/eventForm.js:84-97`, `app/events/service.py:72-74,114-115` | `tests/test_events_write.py:86`, FE `eventForm.test.js:158,231` | Backend validator is weaker than the frontend validator (§5) |
| US-17c | AC1: positive duration shown exactly in the details | ✅ | `src/pages/EventDetailsPage.jsx:269-273` | — | Unit is minutes |
| US-17c | AC2: zero, negative or "unsupported" value rejected | ⚠️ | `app/events/service.py:127-129`, `app/events/schemas.py:79`, `app/events/models.py:97`, `src/lib/eventForm.js:98-100` | `tests/test_events_write.py:86` (0 only) | 0 and negatives are rejected. A value > 2,147,483,647 gives `500 INTERNAL_ERROR` |
| US-21 | AC1: deadline visible to students | ✅ | `src/components/ParticipationSection.jsx:50-57` | — | Only while the event is open for participation |
| US-21 | AC2: invalid deadline blocks publishing | ✅ | `src/lib/eventForm.js:125-130`, `app/events/service.py:123-125` | `tests/test_events_write.py:86`, FE `eventForm.test.js:166` | A deadline in the past is allowed: the story does not define "invalid" (§4.3) |
| US-25 | AC1: exactly one participation method | ✅ | `app/events/models.py:55-69`, `app/events/service.py:139` | `tests/test_events_write.py:119` | Enum + CHECK in the DB |
| US-25 | AC2: only the last chosen method is active | ✅ | `src/lib/eventForm.js:71-80` | FE `eventForm.test.js:127` | — |
| US-26 | AC1: only relevant fields shown, others not required | ✅ | `src/lib/eventForm.js:51-63`, `src/components/EventForm.jsx` (conditional render) | `tests/test_events_write.py:119` | — |
| US-26 | AC2: changing the method changes fields and validation | ✅ | `src/lib/eventForm.js:71-80`, `src/components/EventForm.jsx:113-123` | `tests/test_events_write.py:184` | Errors of inactive fields are cleared |
| US-36 | AC1: valid data passes validation | ✅ | `app/events/service.py:92-140` | `tests/test_events_write.py:59`, FE `eventForm.test.js:142` | — |
| US-36 | AC2: all problems shown, entered values kept | ✅ | `app/events/service.py:190-192` (one `422`), `src/components/EventForm.jsx:126-151`, `src/components/ErrorSummary.jsx` | `tests/test_events_write.py:86`, FE `eventForm.test.js:187` | Client and server errors appear on different attempts (§4.3) |
| US-39 | AC1: published event in the catalog under the right organisation | ✅ | `app/events/service.py:185-206`, `app/events/service.py:164` | `tests/test_events_write.py:59` | — |
| US-39 | AC2: validation or permission error → event not published | ✅ | `app/events/service.py:190-192`, `app/events/router.py:74-75` | `tests/test_events_write.py:86,299` | `_count == 0` |
| US-41 | AC1: confirmation + a way to view the event | ✅ | `src/components/PublicationConfirmation.jsx:39-85` | — (no DOM tests) | Link "Переглянути подію" (View event) |
| US-41 | AC2: no false success | ✅ | `src/api/events.js:20-22`, `src/api/http.js:57-59`, `src/pages/CreateEventPage.jsx:47-55` | — | Confirmation shown only on `201` |
| US-43 | AC1: stable URL available and works for a member | ✅ | `app/events/models.py:114-116`, `src/components/PublicationConfirmation.jsx:21,49-70`, `src/pages/EventDetailsPage.jsx:339-345` | `tests/test_events_cancel.py:70`, `tests/test_events.py:118` | — |
| US-43 | AC2: unpublished event not shown as public | ✅ (N/A) | `app/events/service.py:190-192` | `tests/test_events_write.py:86` | There are no drafts, so an unpublished event does not exist (G-06) |
| US-44a | AC1: changes visible at the same URL | ✅ | `app/events/service.py:210-251`, `src/pages/EditEventPage.jsx:96-104` | `tests/test_events_write.py:165`, FE `eventForm.test.js:68-139` | `revision` + `FOR UPDATE` lock |
| US-44a | AC2: foreign or invalid change rejected, event unchanged | ✅ | `app/events/service.py:221-234` | `tests/test_events_write.py:207,229,247,323`, FE `eventForm.test.js:184` | — |
| US-44b | AC1: cancelled event not shown as active | ✅ | `app/events/service.py:255-279,164`, `src/pages/EventDetailsPage.jsx:199-204,321-325` | `tests/test_events_cancel.py:47,70` | Banner "Подію скасовано" (Event cancelled) |
| US-44b | AC2: unauthorised or repeated cancel — no change | ✅ | `app/events/service.py:261-267` | `tests/test_events_cancel.py:86,111,122,134` | — |
| US-45a | AC1: subscription and "subscribed" state | ✅ | `app/notifications/service.py:74-86`, `src/components/SubscriptionSection.jsx:30-51,62-64` | `tests/test_subscriptions.py:55,66,75` | — |
| US-45a | AC2: pressing again → unsubscribe, no further emails | ⚠️ | `app/notifications/service.py:90-96`, `app/notifications/worker.py:60-99` | `tests/test_subscriptions.py:88`, `tests/test_notifications_outbox.py:199` | The subscription row is deleted, but `PENDING` rows queued earlier are still sent |
| US-45a | AC3: no subscription for a cancelled/past event | ✅ | `src/pages/EventDetailsPage.jsx:328-338`, `app/notifications/service.py:79-80` | `tests/test_subscriptions.py:130` | UI hides the section, API returns 409 |
| US-45b | AC1: email to the university address with event title and link | ✅ | `app/events/service.py:247-248`, `app/notifications/service.py:20-62`, `app/notifications/emails.py:23-43` | `tests/test_notifications_outbox.py:69`, `tests/test_notifications_worker.py:75` | Real sending through Graph not checked (`MAIL_DRY_RUN=true`) |
| US-45b | AC2: rejected change or no subscription → no email | ✅ | `app/events/service.py:232-234`, `app/notifications/service.py:41-42` | `tests/test_notifications_outbox.py:102,121,133` | — |
| US-45b | AC3: change of other fields → no email | ✅ | `app/events/service.py:247` | `tests/test_notifications_outbox.py:159,171` | Rule D-10 |
| US-45c | AC1: cancellation email | ✅ | `app/events/service.py:275-276`, `app/notifications/emails.py:26-33` | `tests/test_notifications_outbox.py:185`, `tests/test_notifications_worker.py:98` | Real delivery not checked |
| US-45c | AC2: repeated/unauthorised cancel → no email | ✅ | `app/events/service.py:261-264` | `tests/test_notifications_outbox.py:217,228` | — |
| US-47 | AC1: upcoming event available in the catalog | ✅ | `app/events/service.py:164` | `tests/test_events.py:22` | Disappears at its start, not at the end of the day (§4.3) |
| US-47 | AC2: cancelled event not shown as available | ✅ | `app/events/service.py:164` | `tests/test_events.py:22`, `tests/test_events_cancel.py:47` | — |
| US-49 | AC1: browse the list and open details | ✅ | `src/pages/EventsPage.jsx:153-167`, `src/components/EventCard.jsx:189` | `tests/test_events.py:22,36` | — |
| US-49 | AC2: clear empty state | ✅ | `src/pages/EventsPage.jsx:140-144` | `tests/test_events.py:90` | "Поки немає майбутніх подій." (No upcoming events yet.) |
| US-50a | AC1: OR between selected topics | ✅ | `app/events/service.py:165-166`, `src/components/CatalogFilters.jsx:21-50` | `tests/test_events.py:58` | — |
| US-50a | AC2: no results / reset filter | ✅ | `src/pages/EventsPage.jsx:145-152,80-83` | — | — |
| US-50a | AC3: AND with other filters | ✅ | `app/events/service.py:164-174` | `tests/test_events.py:58` | — |
| US-50b | AC1: OR between faculties | ✅ | `app/events/service.py:167-168` | `tests/test_events.py:58` | — |
| US-50b | AC2: no results / reset | ✅ | `src/pages/EventsPage.jsx:145-152` | — | — |
| US-50b | AC3: AND | ✅ | `app/events/service.py:164-174` | `tests/test_events.py:58` | — |
| US-50c | AC1: date range inclusive on both ends | ✅ | `app/events/service.py:171-174`, `src/components/CatalogFilters.jsx:116-143` | `tests/test_events.py:74` | In Kyiv time |
| US-50c | AC2: change or clear the range | ✅ | `src/lib/catalogFilters.js:44-53`, `src/pages/EventsPage.jsx:79` | — | Filter state lives in the URL |
| US-50c | AC3: range open on one side | ✅ | `app/events/service.py:171-174` | `tests/test_events.py:74` | — |
| US-50c | AC4: AND | ✅ | `app/events/service.py:164-174` | `tests/test_events.py:58` | `dateFrom > dateTo` gives `422` (`tests/test_events.py:99`) |
| US-50d | AC1: OR between organisations | ✅ | `app/events/service.py:169-170` | `tests/test_events.py:58` | — |
| US-50d | AC2: no results / reset | ✅ | `src/pages/EventsPage.jsx:145-152` | — | — |
| US-50d | AC3: AND | ✅ | `app/events/service.py:164-174` | `tests/test_events.py:58` | — |
| US-51 | AC1: details shown exactly | ✅ | `src/pages/EventDetailsPage.jsx:211-315` | `tests/test_events.py:118` (API) | — |
| US-51 | AC2: missing optional values not invented | ✅ | `src/pages/EventDetailsPage.jsx:269-309` | — | — |
| US-52a | AC1: Google Form opens as an external resource | ✅ | `src/components/ParticipationSection.jsx:59-74` | — | `target="_blank" rel="noopener noreferrer"` |
| US-52a | AC2: no Google Form button for another method | ✅ | `src/components/ParticipationSection.jsx:36,59` | — | — |
| US-52b | AC1: contacts available | ✅ | `src/components/ParticipationSection.jsx:37-42` | — | `pre-wrap`, text as entered |
| US-52b | AC2: another method does not suggest direct contact | ✅ | `src/components/ParticipationSection.jsx:37` | — | — |
| US-52c | AC1: instructions shown, no internal registration | ✅ | `src/components/ParticipationSection.jsx:43-48`, `src/components/SubscriptionSection.jsx:56-61` | — | "Це не реєстрація на подію." (This is not event registration.) |
| US-52c | AC2: another method does not suggest free entry | ✅ | `src/components/ParticipationSection.jsx:43` | — | — |
| US-55a | AC1: `@ukma.edu.ua` account → member session | ✅ | `app/auth/service.py:45-58,61-80` | `tests/test_auth.py:143,184` | Real Office 365 not checked |
| US-55a | AC2: failure or other domain → refusal | ✅ | `app/auth/service.py:54-57` | `tests/test_auth.py:280` | Subdomain addresses (`x@sub.ukma.edu.ua`) are rejected too (question to PO) |
| US-55b | AC1: guest sees a sign-in prompt, no content | ✅ | `app/events/router.py:27`, `app/auth/dependencies.py:23-30`, `src/api/http.js:50-54`, `src/App.jsx:42-48` | `tests/test_auth.py:403` | Frontend redirect checked manually only |
| US-55b | AC2: after sign-in the guest lands on the requested event | ✅ | `src/api/http.js:25-28`, `src/pages/SignInPage.jsx:20,50`, `app/auth/service.py:36-42`, `app/auth/router.py:129` | `tests/test_auth.py:102,131` | Real sign-in not checked |

## 3. Deviations (⚠️)

### US-02 AC1 — organiser does not land on the dashboard

- **Story:** "the organiser lands on that organisation's dashboard".
- **Code:** a callback without `returnTo` redirects to `DEFAULT_RETURN_TO = "/events"` (`app/auth/service.py:16`, `app/auth/router.py:129`). The organiser sees the catalog with the organisation name and the "Створити подію" (Create event) button (`src/pages/EventsPage.jsx:91-93`; a comment calls this "Organisation dashboard"). The separate "Мої події" (My events) page (`/organisation`) opens only from the menu.
- **Effect:** two places claim to be the "dashboard", and the criterion holds only if the catalog header counts as the "dashboard".
- **Recommendation:** the PO should define what the dashboard is. Then either redirect the organiser to `/organisation` (frontend after `me`, or backend by `managed_organization`), or rewrite AC1 and D-02.

### US-17c AC2 — an "unsupported" duration gives 500

- **Story:** "a supplied duration is zero, negative, or unsupported → the value is rejected".
- **Code:** `StrictInt` without an upper bound (`app/events/schemas.py:79`), only `duration <= 0` is checked (`app/events/service.py:127-129`), the column is `INTEGER` (`app/events/models.py:97`). The client accepts any `^\d+$` (`src/lib/eventForm.js:98-100`). A value above 2,147,483,647 passes both validations, PostgreSQL rejects the INSERT/UPDATE, and the handler returns `500 INTERNAL_ERROR`.
- **Effect:** the organiser sees "Не вдалося опублікувати подію: Unexpected server error." (Could not publish the event: …) with no pointer to the field. Concluded from code analysis, not reproduced by a run.
- **Recommendation:** agree a sensible maximum with the PO (e.g. 7 days in minutes), add the rule to `api-contracts.md` §5.1 and `database-schema.md` §3.5/§5 together, check it on client and server (`422`, field `durationMinutes`), add a test.

### US-45a AC2 — an email may arrive after unsubscribing

- **Story:** "the subscription ends and no further notifications about that event are sent to the member". Contract §6.7 promises the same: "No further emails about the event reach this member".
- **Code:** `unsubscribe` deletes only the `event_subscriptions` row (`app/notifications/service.py:90-96`). `notification_deliveries` in `PENDING`/`SENDING` status for this user are not cancelled, and `deliver` sends them without checking the subscription (`app/notifications/worker.py:60-70`). The window is from 5 s (polling) to ~81 min (retries at 1/5/15/60 min).
- **Effect:** the member unsubscribed but still receives an email. Unlikely, but it breaks the criterion's promise.
- **Recommendation:** on unsubscribe, delete or mark this user's `PENDING` `CHANGED` rows (`CANCELLED` rows are unaffected, since cancellation already deletes subscriptions). Or check the subscription before a `CHANGED` email. Needs a PO decision and a test.

## 4. Undocumented, missing stories, story gaps

### 4.1 Implemented but not described in stories

- **The `/organisation` dashboard with the organisation's upcoming events**, with edit and cancel from the card (`src/pages/OrganisationPage.jsx:37-135`). D-02/A-12 and `api-contracts.md` §3 say there is no list of the organisation's events, and US-04 ("see all upcoming and past events") is out of scope. There is no new API (the catalog filter is used), but the UI behaviour contradicts the documented decision. Docs were not updated.
- **Sign-out and session lifetime** (`app/auth/router.py:155-161`, `app/auth/service.py:103-115`): no story, only assumption A-01. US-05 is out of scope.
- **Public landing page `/`** (`src/pages/LandingPage.jsx`) without a story. It shows no event data, so D-08 is not violated.
- **Developer tools: `make switch-org` and renaming an address to `<email>.disabled`** (`app/seed/seeder.py:65-88`) change the organisation registry, which under D-07 is maintained manually. Acceptable for dev, but dangerous to run against real data.
- **Event seeding** (`app/seed/seeder.py:106-140`) contradicts the status in `database-schema.md` ("seed data never contains events").
- No features outside the MVP (drafts, moderation, RSVP, reminders, auto-posting) **were found**.

### 4.2 Described in scope/journey but no story

- `requirements.md` §1 (journey) still contains "requirements, language, optional capacity", "connected external channels", "generated external posts", "automated content checks… moderator", "posts it to the selected external channels". None of this is in the MVP (A-15, G-16), but the journey is not marked "outside MVP", so the document is misleading.
- The behaviour of a past event's URL ("indicates the event is over", A-13) and a cancelled event ("shows the event as cancelled", A-14) is implemented (`src/pages/EventDetailsPage.jsx:199-210`) but absent from the stories. US-44b AC1 and US-47 AC2 state only negatives.
- Administration of the organisation registry and dictionaries (G-17): no story, only seeding works. `backend/seed/data.json` is missing, so `make seed` without `file=` fails.
- Sign-out, session lifetime, session rotation: no story (see 4.1).
- The `requirements.md` §4 index, `user-stories/README.md` and the `us-*.md` files match (39 = 39); no missing or extra files.

### 4.3 Gaps in the stories themselves

- **Stale conditional "configured as required" criteria.** They remain in US-12a AC2, US-13, US-16b AC2 and US-36 after D-01/D-05. Because of this, US-16b AC2 can be neither met nor tested (the field is always optional).
- **US-12b does not require the start to be in the future.** The rule exists only in A-08 and the contract.
- **US-17c defines no units or limits.** "Unsupported" is defined nowhere, hence the 500 bug.
- **US-21 does not define an "invalid deadline".** Can a deadline be in the past? Should participation close after the deadline? No answer (A-10 only requires "no later than the start").
- **US-47 diverges from A-13 and the code.** The story says "until its scheduled date", A-13 and the code say "until the start time". An event at 10:00 disappears at 10:00 the same day.
- **US-25 AC1, US-39 AC1, US-43 AC2 and US-47 AC2 rely on states that do not exist** ("selection is saved", "has an event that passes validation", "unpublished event"): without drafts (G-06) they cannot be tested as separate states.
- **US-02 does not define the dashboard contents**, while D-02 forbids a list of events.
- **US-36 does not describe the order of errors.** Client errors are shown first; server errors (past date, unknown topic) only after the client ones are fixed, so "every detected issue" takes two attempts.
- **US-44a/US-44b have no criteria for** a revision conflict, the confirmation dialog, irreversibility of cancellation and the look of a cancelled event.
- **US-45a does not describe** emails already queued at the moment of unsubscribing (see §3), nor whether an organiser can subscribe to their own event.
- **US-45b/c do not describe** the language and content of the email (what exactly changed), nor behaviour on delivery failure (NFR-20 exists only in the digest).
- **US-49 lacks** sorting and pagination (D-04). **US-50c lacks** the negative scenario `dateFrom > dateTo`.
- **US-55a/US-55b have no negative scenarios** for a session that expires mid-action (e.g. while filling in the form) and for sign-out.
- **No negative scenarios:** catalog or details load error, network failure during publishing (US-41), unreachable Google Form link (US-52a).
- **US-01 and US-55a effectively duplicate each other** (organiser sign-in and student sign-in are the same flow).

## 5. General project issues

### Critical

None found. The backend checks authorisation on every request (`require_member` at router level, `managed_organization` on every mutation). CSRF is on all mutations (`require_csrf`). Organisation, email and role are never taken from the client. No XSS risks: no `dangerouslySetInnerHTML`, and only `https` URLs are allowed.

### High

1. **The testing report marks unverified items as "Passed"** (`docs/testing-report.md` §2, rows about real Office 365 sign-in and authorised UI scenarios). Real acceptance of sign-in, publishing as a real organisation and email delivery was not performed (`backend/todo-user-stories.md`).
2. **No real registry data.** There are no organisations with registered addresses, topics or faculties (`backend/seed/data.json` missing, D-07, `api-contracts.md` §10.2). Without them the product cannot work for real organisations, and `make seed` fails by default.

### Medium

1. **Duration > INT32 gives 500** (see §3, US-17c).
2. **Unsubscribing does not cancel queued emails** (see §3, US-45a).
3. **After sign-in the organiser lands on `/events`, and the `/organisation` dashboard contradicts D-02/A-12 and `api-contracts.md` §3** (see §3 and §4.1).
4. **English server messages in the Ukrainian UI.** `submissionErrors` shows `details[].message` under fields (`src/lib/eventForm.js:198-207`): the typical case is a past date, because the client does not check for the future, so the field shows "Start must be in the future.". Also `Unexpected server error.`, the CSRF message, and the error in `AuthProvider` (`src/components/AuthProvider.jsx:71`).
5. **No `Cache-Control: no-store` on protected responses** (zero matches in `backend/app`). This is an open ADR-005 item in `backend/todo-user-stories.md`. On a shared computer, event data may stay in the browser cache after sign-out.
6. **A session expiring while filling in the form wipes the input.** On `401`, `redirectToSignIn` reloads the page (`src/api/http.js:25-28,50-54`), and all fields are lost (NFR-16).
7. **Frontend test gaps.** No component or DOM tests, so automated tests do not cover US-13 (markers), US-41 AC2 (no false success), the US-55b redirect, `SubscriptionSection` states, `EventsPage`/`CatalogFilters`. No unit tests for `src/lib/catalogFilters.js` or for `buildPayload` (the create path: `eventForm.test.js` imports only `buildPatch`, `submissionErrors`, `validate`, `valuesFromEvent`, `withField`). A manual check at mobile width was not performed (`docs/testing-report.md` §2).

### Low

1. **The backend `https` validator is weaker than the frontend one.** `_is_https_url` checks `netloc` rather than `hostname` and does not forbid `\` (`app/events/service.py:72-74`). So the API accepts `https://@`, `https://:443` and `https://host\path`, which the frontend rejects.
2. **`AwareDatetime` in pydantic v2 lax mode probably accepts a number (Unix timestamp)** instead of an RFC 3339 string (`app/events/schemas.py:70,80`), although contract §2 requires a string. Not verified by a run.
3. **Text fields `description`, `intendedAudience`, `contactDetails`, `attendanceInstructions` have no upper limit** in either API or DB (`app/events/service.py:37-46`), so the request body size is unbounded (G-18).
4. **`CancelEventDialog` blocks a repeated click only through state, without a ref** (`src/components/CancelEventDialog.jsx:49-52`). A double click may send two requests: the second gets `409`, and after the success the message "Цю подію вже скасовано." (This event is already cancelled.) appears. The backend stays correct.
5. **Different names for one format:** "Офлайн" (Offline) in the form and "Очно" (In person) on the card and details page (`src/lib/eventOptions.js:4,8`).
6. **The worker blocks the whole queue for the `Retry-After` time.** It sleeps `max(2 s, Retry-After)` (`app/notifications/worker.py:113`), and with a large value the rest of the claimed emails wait.
7. **The frontend port is open on all interfaces** (`compose.yaml:74`: `"${FRONTEND_PORT:-5173}:5173"`), while `db` and `backend` are bound to `127.0.0.1`. Through the proxy, `/api` becomes reachable from the local network (a session is still required).
8. **`.disabled` test organisations appear in the organisation filter** (`app/organisations/router.py:14-16`). Dev only.
9. **`backend/seed/data.example.json` contains real university addresses of team members.** Not credentials, but personal data in the repository.
10. **Violation of the "DTOs only in `schemas.py`" rule:** the pydantic model `ErrorDetail` is defined in `app/errors.py:13`.
11. **Doc/code mismatches:**
    - `api-contracts.md` §2: "The frontend then navigates to `/api/auth/login?returnTo=…`". In fact the frontend goes to the `/login?returnTo=…` page (`src/api/http.js:25-28`).
    - `api-contracts.md` §7 lists `AUTHENTICATION_FAILED` (401) and `UNIVERSITY_ACCOUNT_REQUIRED` (403) as JSON codes, but these codes exist only in the `/sign-in?error=…` redirect query.
    - `database-schema.md` (Status): "seed data never contains events" is stale.
    - `docs/AGENTS.md` indexes `docs/test-generation-prompt.md`, which does not exist (`prompts/6.2_test_generation.md` does).
    - The `prompts/` index in root `AGENTS.md` does not mention `6.1_testing_strategy.md`, `6.2_test_generation.md`, `testing-audit-prompt.md`.
    - The D-02 issue is described under Medium, item 3.

Checked with no remarks: no `__init__.py` files, imports are full-path, executive commands only through `make`, `api-contracts.md` and `database-schema.md` agree on fields and enums, frontend enums (`src/lib/eventOptions.js`) match `app/events/models.py`, the Europe/Kyiv time zone is used consistently (`app/events/service.py:34,143-144`, `src/lib/kyivTime.js`, `app/notifications/emails.py:18-19`).

## 6. Questions for the product owner

1. **Organisation dashboard (US-02, D-02):** where should the organiser land after sign-in — `/events` or `/organisation`? Is a list of their own upcoming events allowed? If so, D-02/A-12 and `api-contracts.md` §3 must be updated.
2. **Duration (US-17c):** what is the maximum duration, and in what units?
3. **Deadline (US-21):** may a deadline that has already passed be published or saved? Should the UI close participation after the deadline?
4. **Unsubscribe (US-45a):** should unsubscribing cancel change emails already in the queue?
5. **Catalog visibility (US-47):** does an event leave the catalog at its start (A-13), or at the end of the day / after `start + duration`? The story text should be clarified accordingly.
6. **Real data:** when will there be a registry of organisations with registered addresses, and lists of topics and faculties (D-07)?
7. **Domain:** does NaUKMA have addresses on `ukma.edu.ua` subdomains? Should they have access (currently no)?
8. **Language:** must every user-visible error message be in Ukrainian, including server ones (the contract currently gives English `message`)?
9. **Email content (US-45b):** should the change email say what exactly changed, or are the current date, time and link enough (A-18)?
10. **Acceptance:** who will perform the real Office 365 sign-in (Entra secret) and real email delivery, and when, to close the criteria marked "e2e not verified"?

## 7. Product owner answers (2026-12-02)

| # | Decision | Effect on the audit |
|---|---|---|
| 1 | After sign-in the organiser lands on `/organisation` — the page listing their own upcoming events | US-02 AC1 stays ⚠️ until the redirect is fixed. A list of own events is allowed, so D-02/A-12 and `api-contracts.md` §3 must be updated |
| 2 | Maximum duration is the largest supported one (the `INTEGER` limit, 2,147,483,647 min) | US-17c AC2 stays ⚠️: a larger value must give `422` on `durationMinutes`, not `500`. The limit must go into both contracts |
| 3 | After the registration deadline the event stays in the catalog, and the details page shows a "registration closed" label | **Not implemented.** The deadline is currently only displayed (`src/components/ParticipationSection.jsx:50-57`), with no label after it passes. Catalog visibility need not change (`app/events/service.py:164`). Needs a new criterion in US-21 and a frontend change |
| 4 | Unsubscribing cancels change emails already in the queue | US-45a AC2 stays ⚠️ until fixed |
| 5 | An event without a deadline disappears at its start | Code matches. The US-47 text ("until its scheduled date") should be clarified |
| 6 | Only mock data exists | The "no real data" finding is dropped as a defect: it is a known limitation of the course project |
| 7 | Only addresses exactly on the `ukma.edu.ua` domain have access | Code matches (`app/auth/service.py:56-57`) |
| 8 | Ukrainian server messages are not required | Medium issue 4 is dropped |
| 9 | Change email: a notice of the change, current date and time, link | Code matches (`app/notifications/emails.py:34-42`) |
| 10 | Office 365 sign-in and authorised UI scenarios were checked manually | High issue 1 is dropped. Recommended to rewrite the explanations in the `docs/testing-report.md` §2 rows, since the text still says sign-in was not performed |

### 7.1 Fixes following the PO decisions (2026-12-02)

The decisions are recorded as D-11…D-14 in `docs/analysis/requirements-digest.md`, in "Scope changes of 2026-12-02" (`docs/requirements.md`), in both contracts and in stories US-02, US-17c, US-21, US-45a, US-47.

| Finding | Fix | Test |
|---|---|---|
| US-02 AC1 | Sign-in without `returnTo` takes an organiser to `/organisation`, other members to `/events` (`app/auth/service.py` `default_landing`, `app/auth/router.py`) | `tests/test_auth.py` `test_organiser_without_return_to_lands_on_dashboard` |
| US-17c AC2 | A duration above 2147483647 gives `422` on `durationMinutes` (`app/events/service.py` `MAX_DURATION_MINUTES`); the client checks the same limit (`src/lib/eventForm.js`) | `tests/test_events_write.py` (`test_create_validation_errors`, `test_create_accepts_largest_supported_duration`), FE `eventForm.test.js` |
| US-45a AC2 | Unsubscribing deletes this member's `PENDING` `CHANGED` emails about the event in the same transaction (`app/notifications/service.py` `unsubscribe`) | `tests/test_notifications_outbox.py` `test_unsubscribe_drops_queued_change_emails` |
| US-21 (new AC3) | After the deadline the event page shows "Реєстрацію закрито" (Registration closed) and hides the Google Form button; the event stays in the catalog (`src/lib/eventStatus.js`, `src/pages/EventDetailsPage.jsx`, `src/components/ParticipationSection.jsx`) | FE `eventStatus.test.js` |
| Doc mismatches | Fixed `api-contracts.md` §2/§3/§4/§6.7 and the `database-schema.md` status | — |

`make check`: exit 0, pytest 203 passed, Vitest 68 passed. The new page states (the "Реєстрацію закрито" label, the organiser redirect) are not covered by DOM-level automated tests; they need a manual check with a session.
