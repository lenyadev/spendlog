import { request } from './client';
import { ApiError } from './errors';
import type { components } from './schema';
import type { StarterCategory } from '#lib/constants/starterCategories.ts';

export type Category = components['schemas']['CategoryRead'];
export type CategoryGroup = components['schemas']['CategoryGroup'];
export type CategoryIcon = components['schemas']['CategoryIcon'];
type CategoryCreatePayload = components['schemas']['CategoryCreate'];
type CategoryUpdatePayload = components['schemas']['CategoryUpdate'];

export function listCategories() {
	return request<Category[]>('GET', '/categories');
}

export function createCategory(
	name: string,
	group: CategoryGroup | null = null,
	icon: CategoryIcon | null = null
) {
	const body: CategoryCreatePayload = { name, group, icon };
	return request<Category>('POST', '/categories', body);
}

export function updateCategory(
	id: number,
	name: string,
	group: CategoryGroup | null = null,
	icon: CategoryIcon | null = null
) {
	const body: CategoryUpdatePayload = { name, group, icon };
	return request<Category>('PUT', `/categories/${id}`, body);
}

export function deleteCategory(id: number) {
	return request<void>('DELETE', `/categories/${id}`);
}

export async function createDefaultCategories(items: readonly StarterCategory[]) {
	const created: Category[] = [];
	for (const item of items) {
		try {
			created.push(await createCategory(item.name, item.group, item.icon));
		} catch (e) {
			if (e instanceof ApiError && e.status === 409) continue;
			throw e;
		}
	}
	return created;
}
