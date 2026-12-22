import { SvelteMap } from 'svelte/reactivity';
import {
	getAllocationReport,
	getCategoriesReport,
	type AllocationReport,
	type CategoryReport
} from '#lib/api/reports.js';
import {
	listCategories,
	type Category,
	type CategoryGroup,
	type CategoryIcon
} from '#lib/api/categories.js';
import { getAnalyticsComparison, type AnalyticsComparison } from '#lib/api/analytics.js';
import type { TransactionType } from '#lib/api/transactions.js';
import { fromCents, toCents } from '#lib/money.js';

export class AnalyticsState {
	#report = $state<CategoryReport | null>(null);
	#allocation = $state<AllocationReport | null>(null);
	#comparison = $state<AnalyticsComparison | null>(null);
	#categories = $state<Category[]>([]);
	#categoriesLoaded = false;
	#loading = $state(true);
	#error = $state('');
	#lastRequest = 0;

	groupFilter = $state<CategoryGroup | ''>('');

	get report() {
		return this.#report;
	}
	get allocation() {
		return this.#allocation;
	}
	get comparison() {
		return this.#comparison;
	}
	get loading() {
		return this.#loading;
	}
	get error() {
		return this.#error;
	}

	readonly categoryIcons = $derived(
		new SvelteMap<number, CategoryIcon | null>(this.#categories.map((c) => [c.id, c.icon ?? null]))
	);

	readonly rows = $derived.by(() => {
		if (!this.#report) return [];
		const filtered = this.groupFilter
			? this.#report.items.filter((item) => item.group === this.groupFilter)
			: this.#report.items;

		return [...filtered].sort((a, b) => {
			const x = toCents(a.total);
			const y = toCents(b.total);
			return x < y ? 1 : x > y ? -1 : 0;
		});
	});

	readonly filteredTotal = $derived.by(() => {
		if (!this.#report) return '0.00';
		if (!this.groupFilter) return this.#report.total;
		const sum = this.rows.reduce((acc, item) => acc + toCents(item.total), 0n);
		return fromCents(sum);
	});

	async load(from: string, to: string, type: TransactionType) {
		if (!from || !to || from > to) return;

		const id = ++this.#lastRequest;
		this.#loading = true;
		this.#error = '';

		const month = from.slice(0, 7);

		try {
			const categoriesPromise = this.#categoriesLoaded
				? Promise.resolve(this.#categories)
				: listCategories().catch(() => [] as Category[]);

			const [categoryResult, allocationResult, comparisonResult, categoriesResult] =
				await Promise.all([
					getCategoriesReport({
						date_from: from,
						date_to: to,
						type
					}),
					getAllocationReport(month),
					getAnalyticsComparison().catch(() => null),
					categoriesPromise
				]);
			if (id !== this.#lastRequest) return;
			this.#report = categoryResult;
			this.#allocation = allocationResult;
			this.#comparison = comparisonResult;
			if (!this.#categoriesLoaded) {
				this.#categories = categoriesResult;
				this.#categoriesLoaded = true;
			}
		} catch {
			if (id !== this.#lastRequest) return;
			this.#error = 'Не удалось загрузить отчёт';
		} finally {
			if (id === this.#lastRequest) this.#loading = false;
		}
	}
}
