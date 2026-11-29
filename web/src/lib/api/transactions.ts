import { request } from './client';
import type { components } from './schema';

export type Transaction = components['schemas']['TransactionRead'];
export type TransactionPage = components['schemas']['TransactionPage'];
export type TransactionType = components['schemas']['TransactionType'];

type TransactionPayload = components['schemas']['TransactionCreate'];
export type TransactionInput = Omit<TransactionPayload, 'amount'> & {
  amount: string;
};

export type TransactionFilters = {
  type?: TransactionType;
  category_id?: number;
  date_from?: string;
  date_to?: string;
  limit?: number;
  offset?: number;
};

function buildQuery(filters: TransactionFilters): string {
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(filters)) {
    if (value !== undefined && value !== '') {
      params.set(key, String(value));
    }
  }
  const query = params.toString();
  return query ? `?${query}` : '';
}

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
