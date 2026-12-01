import { request } from './client';
import { ApiError } from './errors';
import type { components } from './schema';

export type Category = components['schemas']['CategoryRead'];
type CategoryPayload = components['schemas']['CategoryCreate'];

export function listCategories() {
  return request<Category[]>('GET', '/categories');
}

export function createCategory(name: string) {
  const body: CategoryPayload = { name };
  return request<Category>('POST', '/categories', body);
}

export function renameCategory(id: number, name: string) {
  const body: CategoryPayload = { name };
  return request<Category>('PUT', `/categories/${id}`, body);
}

export function deleteCategory(id: number) {
  return request<void>('DELETE', `/categories/${id}`);
}

export async function createDefaultCategories(names: readonly string[]) {
  const created: Category[] = [];
  for (const name of names) {
    try {
      created.push(await createCategory(name));
    } catch (e) {
      if (e instanceof ApiError && e.status === 409) continue;
      throw e;
    }
  }
  return created;
}
