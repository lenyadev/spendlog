import { describe, expect, it } from 'vitest';
import {
  formatMoney,
  formatShare,
  normalizeAmount,
  toCents,
  fromCents,
} from './money';

const NBSP = '\u00A0';

describe('formatMoney', () => {
  it.each([
    ['1234567.5', `1${NBSP}234${NBSP}567,50`],
    ['0.1', '0,10'],
    ['1500.00', `1${NBSP}500,00`],
    ['-1500.00', `−1${NBSP}500,00`],
    ['5', '5,00'],
  ])('formats %s', (input, expected) => {
    expect(formatMoney(input)).toBe(expected);
  });
});

describe('normalizeAmount', () => {
  it.each([
    ['150,5', '150.5'],
    ['1 500', '1500'],
    ['1500.00', '1500.00'],
    ['0.05', '0.05'],
  ])('accepts %s', (input, expected) => {
    expect(normalizeAmount(input)).toBe(expected);
  });

  it.each(['', 'abc', '12.345', '-5', '1e5', '12345678901'])(
    'rejects "%s"',
    (input) => {
      expect(normalizeAmount(input)).toBeNull();
    },
  );
});

describe('toCents', () => {
  it('converts strings to bigint cents without float errors', () => {
    expect(toCents('0.1') + toCents('0.2')).toBe(30n);
    expect(toCents('1234.50')).toBe(123450n);
    expect(toCents('-5.5')).toBe(-550n);
  });
});

describe('formatShare', () => {
  it('computes percentage with one decimal', () => {
    expect(formatShare('23200', '64800')).toBe('35.8');
    expect(formatShare('50', '100')).toBe('50.0');
  });

  it('returns 0.0 for zero or negative total', () => {
    expect(formatShare('5', '0')).toBe('0.0');
    expect(formatShare('5', '-10')).toBe('0.0');
  });
});

describe('fromCents', () => {
  it('converts cents back to a decimal string', () => {
    expect(fromCents(123450n)).toBe('1234.50');
    expect(fromCents(5n)).toBe('0.05');
    expect(fromCents(0n)).toBe('0.00');
    expect(fromCents(-550n)).toBe('-5.50');
  });

  it('computes a balance without float errors', () => {
    expect(fromCents(toCents('99.90') - toCents('0.95'))).toBe('98.95');
  });
});
