"""Load seed data into PostgreSQL, or flip dev organiser accounts.

`make seed [file=<path>]` applies the whole file in one transaction, in this order:
1. organisations, topics and faculties are upserted by slug / code; rows missing from the file are left untouched;
2. `accounts` (development only) get each `is_org` applied, see `set_organiser`, and a `users` row is
   pre-registered for every listed account that has not signed in yet (identity provider `seed`), so its
   events can be inserted without signing in; the first real Office 365 sign-in takes that row over;
3. an event is inserted once per (organisation, title) and only when its `organization_email` is both an
   organisation's registered address and a user (the publisher, created_by_user_id); otherwise it is
   skipped with a reason.

`make switch-org email=<all|email>` flips the organiser state of one listed account or of every listed account.
Only accounts listed in the file are ever touched. A user manages an organisation iff their email equals its
`registered_email` (C-02), so:
- granting points an organisation at the email: an existing one disabled earlier is re-enabled,
  otherwise the account's named organisation (`organization_name` / `organization_slug`) is created, or a
  test organisation named after the email when the account names none; an existing organisation is renamed
  to the account's name and slug when they differ;
- revoking renames the organisation's address to `<email>.disabled`, which no user can hold,
  so the organisation and its events are kept and a later grant restores them.
"""

import argparse
import re
import sys
import uuid
from datetime import UTC, datetime
from pathlib import Path

from pydantic import TypeAdapter, ValidationError
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.auth.models import User
from app.auth.service import SEED_IDENTITY_PROVIDER
from app.db.session import SessionLocal
from app.dictionaries.models import Faculty, Topic
from app.events.models import Event, EventStatus
from app.events.service import validate_event
from app.organisations.models import Organization
from app.seed.schemas import EventSeed, OrganiserAccount, SeedFile, UniversityEmail

DEFAULT_FILE = Path("seed/data.json")
DISABLED_SUFFIX = ".disabled"


def _upsert(session: Session, model: type, key: str, rows: list[dict]) -> None:
    if not rows:
        return
    statement = insert(model).values(rows)
    updates = {column: statement.excluded[column] for column in rows[0] if column != key}
    session.execute(statement.on_conflict_do_update(index_elements=[key], set_=updates))


def _by_email(session: Session, email: str) -> Organization | None:
    return session.scalars(select(Organization).where(Organization.registered_email == email)).first()


def _test_organization(email: str) -> Organization:
    local = email.partition("@")[0]
    return Organization(
        name=f"Test organisation ({local})",
        slug="test-" + re.sub(r"[^a-z0-9]+", "-", local).strip("-"),
        registered_email=email,
    )


def _check_slug_free(session: Session, email: str, slug: str, own_id: uuid.UUID | None = None) -> None:
    holder = session.scalars(select(Organization).where(Organization.slug == slug)).first()
    if holder is not None and holder.id != own_id:
        raise ValueError(f"{email}: slug '{slug}' is taken by another organisation")


def _rename(session: Session, email: str, organization: Organization, name: str | None, slug: str | None) -> str:
    """Give an existing organisation the account's name and slug; returns a report suffix ('' when unchanged)."""
    if name is None or slug is None or (organization.name, organization.slug) == (name, slug):
        return ""
    _check_slug_free(session, email, slug, organization.id)
    old = organization.name
    organization.name, organization.slug = name, slug
    session.flush()
    return f", renamed '{old}' to '{name}'"


def set_organiser(
    session: Session, email: str, is_org: bool, name: str | None = None, slug: str | None = None
) -> str:
    """Apply one toggle; the caller owns the transaction. Returns a one-line report.

    `name` / `slug` (given together) are the organisation the account publishes for; granting creates it or
    renames the account's existing organisation to it. Without them a test organisation is created.
    """
    active, disabled = _by_email(session, email), _by_email(session, email + DISABLED_SUFFIX)
    if is_org:
        if active is not None:
            return f"{email}: already manages '{active.name}'" + _rename(session, email, active, name, slug)
        if disabled is not None:
            disabled.registered_email = email
            session.flush()
            return f"{email}: re-enabled '{disabled.name}'" + _rename(session, email, disabled, name, slug)
        if name is not None and slug is not None:
            organization = Organization(name=name, slug=slug, registered_email=email)
        else:
            organization = _test_organization(email)
        _check_slug_free(session, email, organization.slug)
        session.add(organization)
        session.flush()
        return f"{email}: created '{organization.name}'"
    if active is None:
        return f"{email}: already a plain member"
    if disabled is not None:
        # registered_email is unique: a second disabled organisation for the same email cannot exist
        raise ValueError(f"{email}: '{disabled.name}' is already disabled for this email; fix one of them by hand")
    active.registered_email = email + DISABLED_SUFFIX
    session.flush()
    return f"{email}: disabled '{active.name}' (now a plain member)"


def _apply(session: Session, account: OrganiserAccount, is_org: bool) -> str:
    return set_organiser(session, account.email, is_org, account.organization_name, account.organization_slug)


def switch_organiser(session: Session, account: OrganiserAccount) -> str:
    """Flip one account: an organiser becomes a plain member, anyone else becomes an organiser."""
    return _apply(session, account, _by_email(session, account.email) is None)


def register_account(session: Session, email: str, now: datetime) -> str | None:
    """Pre-register a listed account as a signed-in user (dev only); returns a report line, None when it exists."""
    if session.scalars(select(User.id).where(User.email == email)).first() is not None:
        return None
    session.add(
        User(
            identity_provider=SEED_IDENTITY_PROVIDER,
            provider_subject=email,
            email=email,
            created_at=now,
            last_login_at=now,
        )
    )
    session.flush()
    return f"{email}: registered as a signed-in user (seed placeholder until the first real sign-in)"


def _switch_targets(accounts: list[OrganiserAccount], target: str, path: Path) -> list[OrganiserAccount]:
    if target == "all":
        return list(accounts)
    email = TypeAdapter(UniversityEmail).validate_python(target)
    matches = [account for account in accounts if account.email == email]
    if not matches:
        raise ValueError(f"{email} is not listed in {path}; only listed test accounts can be switched")
    return matches


def _insert_event(session: Session, row: EventSeed, now: datetime) -> str | None:
    """Insert one event; returns the reason it was skipped, or None when it was inserted."""
    organization = _by_email(session, row.organization_email)
    if organization is None:
        return "no organisation has this registered address (add it to `accounts` with is_org: true)"
    user = session.scalars(select(User).where(User.email == row.organization_email)).first()
    if user is None:
        return "no user has this email (list it in `accounts` or sign in once)"
    duplicate = select(Event.id).where(Event.organization_id == organization.id, Event.title == row.title)
    if session.scalars(duplicate).first() is not None:
        return "already exists"

    topic_id = session.scalars(select(Topic.id).where(Topic.code == row.topic_code)).first()
    faculty_id = session.scalars(select(Faculty.id).where(Faculty.code == row.faculty_code)).first()
    if topic_id is None or faculty_id is None:
        return f"unknown topic_code '{row.topic_code}' or faculty_code '{row.faculty_code}'"

    state = row.model_dump(exclude={"organization_email", "topic_code", "faculty_code"})
    state.update(topic_id=topic_id, faculty_id=faculty_id)
    if errors := validate_event(session, state, now):
        return "invalid: " + "; ".join(f"{error.field}: {error.message}" for error in errors)

    session.add(
        Event(
            **state,
            organization_id=organization.id,
            created_by_user_id=user.id,
            status=EventStatus.PUBLISHED.value,
            revision=1,
            published_at=now,
            updated_at=now,
        )
    )
    session.flush()
    return None


def seed(session: Session, data: SeedFile, report=print) -> dict[str, int]:
    """Apply the whole file; the caller owns the transaction. Account changes and skipped events go to `report`.

    Raises ValueError when an account cannot be toggled, so the caller's transaction rolls back.
    """
    _upsert(session, Organization, "slug", [row.model_dump() for row in data.organizations])
    _upsert(session, Topic, "code", [row.model_dump() for row in data.topics])
    _upsert(session, Faculty, "code", [row.model_dump() for row in data.faculties])
    now, inserted = datetime.now(UTC), 0
    for account in data.accounts:
        report(_apply(session, account, account.is_org))
        if (registered := register_account(session, account.email, now)) is not None:
            report(registered)

    for row in data.events:
        if (reason := _insert_event(session, row, now)) is None:
            inserted += 1
        else:
            report(f"skipped event '{row.title}' ({row.organization_email}): {reason}")
    return {
        "organizations": len(data.organizations),
        "topics": len(data.topics),
        "faculties": len(data.faculties),
        "accounts": len(data.accounts),
        "events": inserted,
    }


def _load(path: Path) -> SeedFile:
    if not path.is_file():
        raise ValueError(f"seed file not found: {path}")
    return SeedFile.model_validate_json(path.read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--switch", metavar="ALL|EMAIL", help="flip one listed account, or every listed one")
    parser.add_argument(
        "--file", type=Path, help=f"seed JSON (default: {DEFAULT_FILE})"
    )
    args = parser.parse_args()
    path = args.file or DEFAULT_FILE

    try:
        data = _load(path)
        with SessionLocal.begin() as session:
            if args.switch is None:
                counts = seed(session, data)
                print(f"seeded from {path}: " + ", ".join(f"{count} {name}" for name, count in counts.items()))
            else:
                for account in _switch_targets(data.accounts, args.switch.strip().lower(), path):
                    print(switch_organiser(session, account))
    except (ValueError, ValidationError) as error:
        print(f"seeding from {path} failed, nothing changed:\n{error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
