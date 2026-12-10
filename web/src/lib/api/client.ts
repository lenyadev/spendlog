import { get } from 'svelte/store';
import { accessToken } from '#lib/stores/auth.js';
import { ApiError, ValidationError } from './errors';
import { translateValidation, type ValidationItem } from './validation-messages';
import { goto } from '$app/navigation';
import { resolve } from '$app/paths';

const BASE_URL = import.meta.env.VITE_API_URL || '/api';

type Method = 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE';

function parseFields(body: unknown): Record<string, string> {
	const fields: Record<string, string> = {};
	const detail = (body as { detail?: ValidationItem[] }).detail;
	if (Array.isArray(detail)) {
		for (const item of detail) {
			const name = item.loc.slice(1).join('.') || 'non_field';
			fields[name] = translateValidation(item);
		}
	}
	return fields;
}

export async function request<T>(
	method: Method,
	path: string,
	body?: unknown,
	customFetch: typeof fetch = fetch
): Promise<T> {
	const isForm = body instanceof URLSearchParams;
	const headers: Record<string, string> = {};
	if (body !== undefined && !isForm) {
		headers['Content-Type'] = 'application/json';
	}

	const token = get(accessToken);
	if (token) {
		headers['Authorization'] = `Bearer ${token}`;
	}

	const res = await customFetch(`${BASE_URL}${path}`, {
		method,
		headers,
		body: body === undefined ? undefined : isForm ? body : JSON.stringify(body)
	});

	if (res.status === 401) {
		accessToken.set(null);
		await goto(resolve('/(guest)/login'));
		throw new ApiError(401, 'Unauthorized');
	}

	if (res.status === 422) {
		throw new ValidationError(parseFields(await res.json()));
	}

	if (!res.ok) {
		const data = await res.json().catch(() => null);
		const message = typeof data?.detail === 'string' ? data.detail : res.statusText;
		throw new ApiError(res.status, message);
	}

	if (res.status === 204) {
		return undefined as T;
	}

	return (await res.json()) as T;
}
