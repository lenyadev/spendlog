import { describe, expect, it } from 'vitest';
import { dayEndToApi, dayStartToApi, fromApiDate, toApiDate } from './dates';

describe('toApiDate and fromApiDate', () => {
  it('round-trips a local datetime', () => {
    const local = '2026-11-29T14:30';
    expect(fromApiDate(toApiDate(local))).toBe(local);
  });

  it('produces an ISO string with explicit zone', () => {
    expect(toApiDate('2026-11-29T14:30')).toMatch(/Z$/);
  });
});

describe('period bounds', () => {
  it('sends plain dates without time', () => {
    expect(dayStartToApi('2026-11-29')).toBe('2026-11-29');
    expect(dayEndToApi('2026-11-29')).toBe('2026-11-29');
  });
});
