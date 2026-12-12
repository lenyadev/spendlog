import { getCategoriesReport, type CategoryReport } from '#lib/api/reports.js';
import type { CategoryGroup } from '#lib/api/categories.js';
import type { TransactionType } from '#lib/api/transactions.js';
import { fromCents, toCents } from '#lib/money.js';
import { calculateGroupTotals } from '#lib/groupTotals.js';

export class AnalyticsState {
	#report = $state<CategoryReport | null>(null);
	#loading = $state(true);
	#error = $state('');
	#lastRequest = 0;

	groupFilter = $state<CategoryGroup | ''>('');

	get report() {
		return this.#report;
	}
	get loading() {
		return this.#loading;
	}
	get error() {
		return this.#error;
	}

	readonly groupTotals = $derived(calculateGroupTotals(this.#report?.items ?? []));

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

		try {
			const result = await getCategoriesReport({
				date_from: from,
				date_to: to,
				type
			});
			if (id !== this.#lastRequest) return;
			this.#report = result;
		} catch {
			if (id !== this.#lastRequest) return;
			this.#error = 'Не удалось загрузить отчёт';
		} finally {
			if (id === this.#lastRequest) this.#loading = false;
		}
	}
}
