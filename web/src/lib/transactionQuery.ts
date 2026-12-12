import { SvelteURLSearchParams } from 'svelte/reactivity';
import { dayStartToApi, dayEndToApi } from '#lib/dates.js';
import type { CategoryGroup } from '#lib/api/categories.js';
import type { TransactionFilters } from '#lib/api/transactions.js';

export const TX_PAGE_LIMIT = 10;

export function parseTransactionQuery(searchParams: Pick<URLSearchParams, 'get'>) {
	const param = (key: string) => searchParams.get(key) ?? '';

	const rawType = param('type');
	const typeFilter = rawType === 'expense' || rawType === 'income' ? rawType : '';

	const rawGroup = param('group');
	const groupFilter: CategoryGroup | '' =
		rawGroup === 'needs' || rawGroup === 'wants' || rawGroup === 'future' ? rawGroup : '';

	const categoryFilter = param('category_id');
	const dateFrom = param('date_from');
	const dateTo = param('date_to');
	const offset = Number(param('offset')) || 0;

	const hasFilters = !!(typeFilter || groupFilter || categoryFilter || dateFrom || dateTo);

	const filters: TransactionFilters = {
		type: typeFilter || undefined,
		group: groupFilter || undefined,
		category_id: categoryFilter ? Number(categoryFilter) : undefined,
		date_from: dateFrom ? dayStartToApi(dateFrom) : undefined,
		date_to: dateTo ? dayEndToApi(dateTo) : undefined,
		limit: TX_PAGE_LIMIT,
		offset
	};

	return {
		typeFilter,
		groupFilter,
		categoryFilter,
		dateFrom,
		dateTo,
		offset,
		hasFilters,
		filters
	};
}

export function buildTransactionQuery(
	currentParams: Pick<URLSearchParams, 'toString'>,
	changes: Record<string, string>,
	keepOffset = false
): string {
	const merged = new SvelteURLSearchParams(currentParams.toString());

	for (const [key, value] of Object.entries(changes)) {
		if (value) merged.set(key, value);
		else merged.delete(key);
	}

	if (!keepOffset) merged.delete('offset');

	const query = merged.toString();
	return query ? `?${query}` : '';
}
