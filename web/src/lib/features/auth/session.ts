import { api, hasToken, refresh, setToken, type Schemas } from '#lib/api/client.ts';

const LANDING_KEY = 'spendlog.landing-seen';

export const restoreSession = async () => hasToken() || (await refresh());

export async function login(email: string, password: string) {
	const token = await api<Schemas['Token']>('/auth/login', {
		method: 'POST',
		body: new URLSearchParams({ username: email, password })
	});
	setToken(token.access_token);
}

export async function register(email: string, password: string) {
	await api<Schemas['UserRead']>('/auth/register', {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify({ email, password })
	});
	await login(email, password);
}

export async function logout() {
	try {
		await api('/auth/logout', { method: 'POST' });
	} finally {
		setToken(null);
	}
}

export function landingSeen() {
	try {
		return localStorage.getItem(LANDING_KEY) !== null;
	} catch {
		return false;
	}
}

export function markLandingSeen() {
	try {
		localStorage.setItem(LANDING_KEY, '1');
	} catch {
		// хранилище недоступно: лендинг покажется снова
	}
}
