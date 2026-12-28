import { getContext, setContext } from 'svelte';
import { api, type Schemas } from '#lib/api/client.js';

const APP_STATE_KEY = Symbol('app-state');

export class AppState {
	settings = $state<Schemas['UserSettingsRead']>({
		needs_percent: 50,
		wants_percent: 30,
		future_percent: 20,
		period_start_day: 1
	});
	categories = $state<Schemas['CategoryRead'][]>([]);
	tags = $state<Schemas['TagRead'][]>([]);

	ready = $state(false);
	error = $state('');

	categoryById = (id: number | null | undefined) =>
		id != null ? this.categories.find((c) => c.id === id) : undefined;

	tagById = (id: number | null | undefined) =>
		id != null ? this.tags.find((t) => t.id === id) : undefined;

	loadAll = async () => {
		this.error = '';
		try {
			const [settings, categories, tags] = await Promise.all([
				api<Schemas['UserSettingsRead']>('/users/me/settings'),
				api<Schemas['CategoryRead'][]>('/categories'),
				api<Schemas['TagRead'][]>('/tags').catch(() => [] as Schemas['TagRead'][])
			]);
			this.settings = settings;
			this.categories = categories;
			this.tags = tags;
		} catch (e) {
			this.error = e instanceof Error ? e.message : 'Не удалось загрузить настройки профиля';
		} finally {
			this.ready = true;
		}
	};

	reloadCategories = async () => {
		this.categories = await api<Schemas['CategoryRead'][]>('/categories');
	};

	reloadTags = async () => {
		this.tags = await api<Schemas['TagRead'][]>('/tags');
	};

	updateSettings = async (payload: Partial<Schemas['UserSettingsUpdate']>) => {
		const body: Schemas['UserSettingsUpdate'] = {
			...this.settings,
			...payload
		};
		this.settings = await api<Schemas['UserSettingsRead']>('/users/me/settings', {
			method: 'PUT',
			body: JSON.stringify(body)
		});
	};
}

export function createAppState(): AppState {
	const state = new AppState();
	setContext(APP_STATE_KEY, state);
	return state;
}

export function useAppState(): AppState {
	return getContext<AppState>(APP_STATE_KEY);
}
