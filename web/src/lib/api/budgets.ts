import { request } from './client';
import type { components } from './schema';

export type BudgetsOverview = components['schemas']['BudgetsOverview'];
export type BudgetLimitItem = components['schemas']['BudgetLimitItem'];
type BudgetLimitPayload = components['schemas']['BudgetLimitUpsert'];

export type BudgetLimitInput = Omit<BudgetLimitPayload, 'amount'> & { amount: string };

function withMonth(path: string, month?: string): string {
	return month ? `${path}?month=${encodeURIComponent(month)}` : path;
}

export function getBudgetsOverview(month?: string) {
	return request<BudgetsOverview>('GET', withMonth('/budgets', month));
}

export function putOverallBudget(data: BudgetLimitInput, month?: string) {
	return request<BudgetLimitItem>('PUT', withMonth('/budgets/overall', month), data);
}

export function putCategoryBudget(categoryId: number, data: BudgetLimitInput, month?: string) {
	return request<BudgetLimitItem>(
		'PUT',
		withMonth(`/budgets/categories/${categoryId}`, month),
		data
	);
}

export function deleteOverallBudget(month?: string) {
	return request<void>('DELETE', withMonth('/budgets/overall', month));
}

export function deleteCategoryBudget(categoryId: number, month?: string) {
	return request<void>('DELETE', withMonth(`/budgets/categories/${categoryId}`, month));
}
