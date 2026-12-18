import { request } from './client';
import type { components } from './schema';

export type UserSettings = components['schemas']['UserSettingsRead'];
export type UserSettingsUpdatePayload = components['schemas']['UserSettingsUpdate'];
export type UserProfile = components['schemas']['UserRead'];

export function getMe() {
	return request<UserProfile>('GET', '/auth/me');
}

export function getUserSettings() {
	return request<UserSettings>('GET', '/users/me/settings');
}

export function updateUserSettings(payload: UserSettingsUpdatePayload) {
	return request<UserSettings>('PUT', '/users/me/settings', payload);
}
