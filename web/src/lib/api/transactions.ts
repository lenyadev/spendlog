import { request } from './client';
import { buildQuery } from './query';
import type { components } from './schema';

export type Transaction = components['schemas']['TransactionRead'];
export type TransactionPage = components['schemas']['TransactionPage'];
export type TransactionType = components['schemas']['TransactionType'];
export type CategoryGroup = components['schemas']['CategoryGroup'];

type TransactionPayload = components['schemas']['TransactionCreate'];
export type TransactionInput = Omit<TransactionPayload, 'amount'> & {
	amount: string;
};

export type TransactionFilters = {
	type?: TransactionType;
	group?: CategoryGroup;
	category_id?: number;
	tag_ids?: number[];
	search?: string;
	date_from?: string;
	date_to?: string;
	limit?: number;
	offset?: number;
};

export function listTransactions(filters: TransactionFilters = {}) {
	return request<TransactionPage>('GET', `/transactions${buildQuery(filters)}`);
}

export function createTransaction(data: TransactionInput) {
	return request<Transaction>('POST', '/transactions', data);
}

export function updateTransaction(id: number, data: TransactionInput) {
	return request<Transaction>('PUT', `/transactions/${id}`, data);
}

export function deleteTransaction(id: number) {
	return request<void>('DELETE', `/transactions/${id}`);
}
