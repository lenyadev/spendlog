import { request } from './client';
import type { components } from './schema';

export type Tag = components['schemas']['TagRead'];
export type TagCreate = components['schemas']['TagCreate'];
export type TagUpdate = components['schemas']['TagUpdate'];

export function listTags() {
	return request<Tag[]>('GET', '/tags');
}

export function createTag(data: TagCreate) {
	return request<Tag>('POST', '/tags', data);
}

export function updateTag(id: number, data: TagUpdate) {
	return request<Tag>('PATCH', `/tags/${id}`, data);
}

export function deleteTag(id: number) {
	return request<void>('DELETE', `/tags/${id}`);
}
