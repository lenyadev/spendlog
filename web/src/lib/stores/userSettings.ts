import { getUserSettings, updateUserSettings } from '#lib/api/users.ts';
import { writable } from 'svelte/store';
import type { UserSettings, UserSettingsUpdatePayload } from '#lib/api/users.ts';

const DEFAULTS: UserSettings = {
	needs_percent: 50,
	wants_percent: 30,
	future_percent: 20,
	period_start_day: 1
};

export const userSettings = writable<UserSettings>(DEFAULTS);

/** Гарантирует, что настройки загружены и повторных запросов нет */
export async function ensureUserSettings(): Promise<UserSettings> {
	let current: UserSettings | null = null;
	userSettings.subscribe((v) => (current = v))(); // читаем разово
	if (current) return current;
	const settings = await getUserSettings();
	userSettings.set(settings);
	return settings;
}

export async function saveUserSettings(payload: UserSettingsUpdatePayload) {
	const updated = await updateUserSettings(payload);
	userSettings.set(updated);
	return updated;
}
