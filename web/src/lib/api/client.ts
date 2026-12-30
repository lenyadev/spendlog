import { translateApiError } from './errors.ts';
import type { components } from './schema.d.ts';

export type Schemas = components['schemas'];

let accessToken: string | null = null;
let refreshing: Promise<boolean> | null = null;

export class ApiError extends Error {
	status: number;
	constructor(status: number, message: string) {
		super(message);
		this.status = status;
	}
}

export const setToken = (token: string | null) => (accessToken = token);
export const hasToken = () => accessToken !== null;

// один общий запрос: при ротации два параллельных refresh ломают сессию
export function refresh(): Promise<boolean> {
	refreshing ??= fetch('/api/auth/refresh', { method: 'POST' })
		.then(async (res) => {
			setToken(res.ok ? ((await res.json()) as Schemas['Token']).access_token : null);
			return res.ok;
		})
		.finally(() => (refreshing = null));
	return refreshing;
}

export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
	const headers = new Headers(init?.headers);
	if (typeof init?.body === 'string' && !headers.has('Content-Type')) {
		headers.set('Content-Type', 'application/json');
	}
	const send = () => {
		if (accessToken) headers.set('Authorization', `Bearer ${accessToken}`);
		return fetch(`/api${path}`, { ...init, headers });
	};

	let res = await send();
	const canRetry = !['/auth/login', '/auth/register'].includes(path);
	if (res.status === 401 && canRetry && (await refresh())) res = await send();

	if (!res.ok) {
		const data = await res.json().catch(() => null);
		const message = translateApiError(data?.detail, res.status);
		throw new ApiError(res.status, message);
	}

	return (res.status === 204 ? undefined : await res.json()) as T;
}

export async function apiBlob(
	path: string,
	init: RequestInit = {}
): Promise<{ blob: Blob; filename: string | null }> {
	const headers = new Headers(init?.headers);
	const send = () => {
		if (accessToken) headers.set('Authorization', `Bearer ${accessToken}`);
		return fetch(`/api${path}`, { ...init, headers });
	};

	let res = await send();
	if (res.status === 401 && (await send())) res = await send();

	if (!res.ok) {
		const data = await res.json().catch(() => null);
		const message = translateApiError(data?.detail, res.status);
		throw new ApiError(res.status, message);
	}

	const disposition = res.headers.get('content-disposition') ?? '';
	const match = disposition.match(/filename="([^"]+)"/);
	return {
		blob: await res.blob(),
		filename: match ? match[1] : null
	};
}
