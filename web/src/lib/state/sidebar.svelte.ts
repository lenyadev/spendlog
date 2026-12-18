import { browser } from '$app/env';

const STORAGE_KEY = 'spendlog:sidebar-collapsed';

export class SidebarState {
	#collapsed = $state(false);

	constructor() {
		if (browser) {
			try {
				this.#collapsed = localStorage.getItem(STORAGE_KEY) === '1';
			} catch {}
		}
	}

	get collapsed() {
		return this.#collapsed;
	}

	toggle = () => {
		this.#collapsed = !this.#collapsed;
		if (browser) {
			try {
				localStorage.setItem(STORAGE_KEY, this.#collapsed ? '1' : '0');
			} catch {}
		}
	};
}
