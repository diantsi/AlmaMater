// US-21 — registration deadline: after it passes the details page marks registration as closed
import { describe, expect, it } from 'vitest';
import { isRegistrationClosed } from './eventStatus.js';

const NOW = Date.parse('2099-11-19T16:00:00Z');

describe('US-21 isRegistrationClosed', () => {
  it('is open without a deadline', () => {
    expect(isRegistrationClosed({ registrationDeadline: null }, NOW)).toBe(false);
  });

  it('is open before the deadline', () => {
    expect(isRegistrationClosed({ registrationDeadline: '2099-11-19T16:00:01Z' }, NOW)).toBe(false);
  });

  it('closes exactly at the deadline and stays closed after it', () => {
    expect(isRegistrationClosed({ registrationDeadline: '2099-11-19T16:00:00Z' }, NOW)).toBe(true);
    expect(isRegistrationClosed({ registrationDeadline: '2099-11-18T09:00:00Z' }, NOW)).toBe(true);
  });
});
