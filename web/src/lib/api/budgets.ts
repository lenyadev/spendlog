import { request } from './client';
import type { components } from './schema';

export type BudgetsOverview = components['schemas']['BudgetsOverview'];
export type BudgetLimitItem = components['schemas']['BudgetLimitItem'];
export type LimitPeriodType = components['schemas']['LimitPeriodType'];
type BudgetLimitPayload = components['schemas']['BudgetLimitUpsert'];
type CustomBudgetPayload = components['schemas']['CustomBudgetLimitCreate'];

export type BudgetLimitInput = Omit<BudgetLimitPayload, 'amount'> & { amount: string };
export type CustomBudgetInput = Omit<CustomBudgetPayload, 'amount'> & { amount: string };

function withParams(path: string, params: Record<string, string | undefined>): string {
	const search = new URLSearchParams();
	for (const [key, value] of Object.entries(params)) {
		if (value !== undefined) search.set(key, value);
	}
	const query = search.toString();
	return query ? `${path}?${query}` : path;
}

export function getBudgetsOverview(month?: string) {
	return request<BudgetsOverview>('GET', withParams('/budgets', { month }));
}

export function putOverallBudget(data: BudgetLimitInput, month?: string) {
	return request<BudgetLimitItem>('PUT', withParams('/budgets/overall', { month }), data);
}

export function putCategoryBudget(categoryId: number, data: BudgetLimitInput, month?: string) {
	return request<BudgetLimitItem>(
		'PUT',
		withParams(`/budgets/categories/${categoryId}`, { month }),
		data
	);
}

export function postCustomBudget(data: CustomBudgetInput) {
	return request<BudgetLimitItem>('POST', '/budgets/custom', data);
}

export function deleteOverallBudget(month?: string, period_type?: LimitPeriodType) {
	return request<void>('DELETE', withParams('/budgets/overall', { month, period_type }));
}

export function deleteCategoryBudget(
	categoryId: number,
	month?: string,
	period_type?: LimitPeriodType
) {
	return request<void>(
		'DELETE',
		withParams(`/budgets/categories/${categoryId}`, { month, period_type })
	);
}

export function deleteBudgetById(limitId: number) {
	return request<void>('DELETE', `/budgets/${limitId}`);
}
