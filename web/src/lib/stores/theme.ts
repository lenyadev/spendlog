import { writable } from 'svelte/store';

export type Theme = 'light' | 'dark';

const KEY = 'spendlog_theme';

function initial(): Theme {
  try {
    const saved = localStorage.getItem(KEY);
    if (saved === 'light' || saved === 'dark') return saved;
  } catch {
    // хранилище недоступно: берём настройку системы
  }
  const prefersDark = window.matchMedia?.(
    '(prefers-color-scheme: dark)',
  ).matches;
  return prefersDark ? 'dark' : 'light';
}

export const theme = writable<Theme>(initial());

theme.subscribe((value) => {
  document.documentElement.classList.toggle('dark', value === 'dark');
  try {
    localStorage.setItem(KEY, value);
  } catch {
    // не запоминаем, тема всё равно применилась
  }
});

export function toggleTheme() {
  theme.update((t) => (t === 'dark' ? 'light' : 'dark'));
}
