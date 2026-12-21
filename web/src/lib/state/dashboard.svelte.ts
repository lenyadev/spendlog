import { toast } from 'svelte-sonner';
import { SvelteMap } from 'svelte/reactivity';
import { getCurrentUsage, type LimitUsage } from '#lib/api/limits.js';
import {
	getAllocationReport,
	getCategoriesReport,
	type AllocationReport
} from '#lib/api/reports.js';
import {
	listTransactions,
	createTransaction,
	type Transaction,
	type TransactionInput
} from '#lib/api/transactions.js';
import { listCategories, type Category } from '#lib/api/categories.js';
import { fromCents, toCents } from '#lib/money.js';
import { periodStartDate, todayDate } from '#lib/dates.js';
import { ensureUserSettings } from '#lib/stores/userSettings.js';
import { getAnalyticsComparison, type InsightItem } from '#lib/api/analytics.js';

export class DashboardState {
	#usage = $state<LimitUsage | null>(null);
	#expense = $state<string | null>(null);
	#income = $state<string | null>(null);
	#allocation = $state<AllocationReport | null>(null);
	#insights = $state<InsightItem[]>([]);
	#recent = $state<Transaction[]>([]);
	#categories = $state<Category[]>([]);
	#loading = $state(true);
	#error = $state('');
	#lastRequest = 0;

	get usage() {
		return this.#usage;
	}
	get expense() {
		return this.#expense;
	}
	get income() {
		return this.#income;
	}
	get allocation() {
		return this.#allocation;
	}
	get insights() {
		return this.#insights;
	}
	get recent() {
		return this.#recent;
	}
	get categories() {
		return this.#categories;
	}
	get loading() {
		return this.#loading;
	}
	get error() {
		return this.#error;
	}

	readonly categoryNames = $derived(new SvelteMap(this.#categories.map((c) => [c.id, c.name])));

	readonly balance = $derived(
		this.#income !== null && this.#expense !== null
			? fromCents(toCents(this.#income) - toCents(this.#expense))
			: null
	);

	readonly balanceNegative = $derived(!!this.balance?.startsWith('-'));

	async load(silent = false) {
		const { period_start_day } = await ensureUserSettings();
		const id = ++this.#lastRequest;
		if (!silent) this.#loading = true;
		this.#error = '';

		const period = {
			date_from: periodStartDate(period_start_day),
			date_to: todayDate()
		};

		const results = await Promise.allSettled([
			getCurrentUsage(),
			getCategoriesReport({ ...period, type: 'expense' }),
			getCategoriesReport({ ...period, type: 'income' }),
			listTransactions({ limit: 5 }),
			listCategories(),
			getAllocationReport(),
			getAnalyticsComparison()
		]);

		if (id !== this.#lastRequest) return;

		if (results[0].status === 'fulfilled') this.#usage = results[0].value;
		if (results[1].status === 'fulfilled') {
			this.#expense = results[1].value.total;
		}
		if (results[2].status === 'fulfilled') this.#income = results[2].value.total;
		if (results[3].status === 'fulfilled') this.#recent = results[3].value.items;
		if (results[4].status === 'fulfilled') this.#categories = results[4].value;
		if (results[5].status === 'fulfilled') this.#allocation = results[5].value;
		if (results[6].status === 'fulfilled') this.#insights = results[6].value.insights;

		if (results.some((r) => r.status === 'rejected')) {
			this.#error = 'Часть данных не удалось загрузить';
		}
		this.#loading = false;
	}

	async create(input: TransactionInput) {
		await createTransaction(input);
		toast.success('Операция добавлена');
		await this.load(true);
	}
}
