import { describe, expect, it } from 'vitest';
import { pageTitle } from './titles';

describe('pageTitle', () => {
  it.each([
    ['/', 'Обзор · Spendlog'],
    ['/transactions', 'Операции · Spendlog'],
    ['/limit/', 'Лимит · Spendlog'],
    ['/nope', 'Страница не найдена · Spendlog'],
  ])('%s -> %s', (path, expected) => {
    expect(pageTitle(path)).toBe(expected);
  });
});
