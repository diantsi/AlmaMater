// Derived event states for the details page (api-contracts.md §5.2: the client derives them from the timestamps)

/**
 * The registration deadline has passed (US-21, product-owner decision 2026-12-02): the event stays in the catalog,
 * the details page marks registration as closed. Events without a deadline never close this way
 * @param {{ registrationDeadline: string | null }} event
 * @param {number} [now] epoch milliseconds
 */
export function isRegistrationClosed(event, now = Date.now()) {
  if (!event.registrationDeadline) return false;
  const deadline = Date.parse(event.registrationDeadline);
  return !Number.isNaN(deadline) && deadline <= now;
}
