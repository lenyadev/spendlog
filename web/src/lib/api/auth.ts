import { accessToken } from '#lib/stores/auth.js';
import { request } from './client';
import type { components } from './schema';
import { goto } from '$app/navigation';
import { resolve } from '$app/paths';

type Token = components['schemas']['Token'];
type UserRead = components['schemas']['UserRead'];
type UserCreate = components['schemas']['UserCreate'];
type RegistrationStatus = components['schemas']['RegistrationStatus'];

export async function getRegistrationStatus(customFetch?: typeof fetch) {
	return await request<RegistrationStatus>(
		'GET',
		'/auth/registration-status',
		undefined,
		customFetch
	);
}

export async function logout() {
	try {
		await request<void>('POST', '/auth/logout');
	} catch {
		// server is not accessible or token is invalid
	} finally {
		accessToken.set(null);
		await goto(resolve('/(guest)/login'), { replace: true });
	}
}

export function register(email: string, password: string) {
	const body: UserCreate = { email, password };
	return request<UserRead>('POST', '/auth/register', body);
}

export async function login(email: string, password: string) {
	const form = new URLSearchParams({ username: email, password });
	const data = await request<Token>('POST', '/auth/login', form);
	accessToken.set(data.access_token);
}
