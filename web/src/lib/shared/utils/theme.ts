import { toggleMode } from 'mode-watcher';

export function toggleThemeSmooth() {
	if (
		typeof document === 'undefined' ||
		!('startViewTransition' in document) ||
		window.matchMedia('(prefers-reduced-motion: reduce)').matches
	) {
		toggleMode();
		return;
	}

	document.startViewTransition(() => {
		toggleMode();
	});
}
