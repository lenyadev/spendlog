import { browser } from '$app/env';
import { writable } from 'svelte/store';

export type Theme = 'light' | 'dark';

const KEY = 'spendlog_theme';
const BASE_SYS_KEY = 'spendlog_theme_sys';

function getSystemTheme(): Theme {
	if (!browser) return 'light';
	return window.matchMedia?.('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
}

function resolveTheme(): Theme {
	const sys = getSystemTheme();
	if (!browser) return sys;

	try {
		const saved = localStorage.getItem(KEY);
		const baseSys = localStorage.getItem(BASE_SYS_KEY);

		if (saved === 'light' || saved === 'dark') {
			// Если тема ОС с момента ручного клика изменилась — сбрасываем ручной выбор
			if (baseSys && baseSys !== sys) {
				localStorage.removeItem(KEY);
				localStorage.removeItem(BASE_SYS_KEY);
				return sys;
			}
			return saved;
		}
	} catch {
		// хранилище недоступно
	}

	return sys;
}

export const theme = writable<Theme>(resolveTheme());

function syncWithEnvironment() {
	if (!browser) return;
	const actual = resolveTheme();
	document.documentElement.classList.toggle('dark', actual === 'dark');
	theme.set(actual);
}

if (browser) {
	syncWithEnvironment();

	theme.subscribe((value) => {
		document.documentElement.classList.toggle('dark', value === 'dark');
	});

	// Слушаем смену темы в ОС в реальном времени
	const media = window.matchMedia?.('(prefers-color-scheme: dark)');
	media?.addEventListener('change', syncWithEnvironment);

	// Перепроверяем при возврате во вкладку или после сна
	document.addEventListener('visibilitychange', () => {
		if (document.visibilityState === 'visible') {
			syncWithEnvironment();
		}
	});

	window.addEventListener('pageshow', syncWithEnvironment);
}

export function toggleTheme() {
	const current = document.documentElement.classList.contains('dark') ? 'dark' : 'light';
	const next: Theme = current === 'dark' ? 'light' : 'dark';
	const sys = getSystemTheme();

	try {
		if (next === sys) {
			// Если пользователь переключил тему обратно под ОС — очищаем override
			localStorage.removeItem(KEY);
			localStorage.removeItem(BASE_SYS_KEY);
		} else {
			// Запоминаем выбранную тему и то, какая тема ОС была в этот момент
			localStorage.setItem(KEY, next);
			localStorage.setItem(BASE_SYS_KEY, sys);
		}
	} catch {
		// игнорируем
	}

	theme.set(next);
}
