import { request } from './client';
import type { components } from './schema';

export type Template = components['schemas']['TemplateRead'];
export type TemplateCreate = components['schemas']['TemplateCreate'];
export type TemplateUpdate = components['schemas']['TemplateUpdate'];

export function listTemplates() {
	return request<Template[]>('GET', '/templates');
}

export function getTemplate(id: number) {
	return request<Template>('GET', `/templates/${id}`);
}

export function createTemplate(data: TemplateCreate) {
	return request<Template>('POST', '/templates', data);
}

export function updateTemplate(id: number, data: TemplateUpdate) {
	return request<Template>('PUT', `/templates/${id}`, data);
}

export function deleteTemplate(id: number) {
	return request<void>('DELETE', `/templates/${id}`);
}
