import { request } from './client';
import { buildQuery } from './query';
import type { components } from './schema';
import type { TransactionType } from './transactions';

export type CategoryReport = components['schemas']['CategoryReport'];
export type CategoryTotal = components['schemas']['CategoryTotal'];

export type ReportFilters = {
  date_from?: string;
  date_to?: string;
  type?: TransactionType;
};

export function getCategoriesReport(filters: ReportFilters = {}) {
  return request<CategoryReport>(
    'GET',
    `/reports/categories${buildQuery(filters)}`,
  );
}
