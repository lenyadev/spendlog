import { describe, expect, it } from 'vitest';
import {
  dayEndToApi,
  dayStartToApi,
  fromApiDate,
  toApiDate,
  presetRange,
} from './dates';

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

describe('presetRange', () => {
  const now = new Date(2026, 10, 29); // 29 ноября 2026

  it('today', () => {
    expect(presetRange('today', now)).toEqual({
      from: '2026-11-29',
      to: '2026-11-29',
    });
  });

  it('last 7 days including today', () => {
    expect(presetRange('week', now)).toEqual({
      from: '2026-11-23',
      to: '2026-11-29',
    });
  });

  it('current month up to today', () => {
    expect(presetRange('month', now)).toEqual({
      from: '2026-11-01',
      to: '2026-11-29',
    });
  });

  it('previous month in full', () => {
    expect(presetRange('prev-month', now)).toEqual({
      from: '2026-10-01',
      to: '2026-10-31',
    });
  });

  it('previous month across the year boundary', () => {
    expect(presetRange('prev-month', new Date(2027, 0, 15))).toEqual({
      from: '2026-12-01',
      to: '2026-12-31',
    });
  });
});
