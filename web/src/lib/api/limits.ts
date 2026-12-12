import { request } from './client';
import type { components } from './schema';

export type LimitUsage = components['schemas']['LimitUsage'];
export type Limit = components['schemas']['LimitRead'];

type LimitPayload = components['schemas']['LimitCreate'];
export type LimitInput = Omit<LimitPayload, 'amount'> & { amount: string };

export function getCurrentUsage() {
	return request<LimitUsage>('GET', '/limits/current');
}

export function createLimit(data: LimitInput) {
	return request<Limit>('POST', '/limits', data);
}

export function updateLimit(data: LimitInput) {
	return request<Limit>('PUT', '/limits', data);
}

export function deleteCurrentLimit() {
	return request<void>('DELETE', '/limits/current');
}
