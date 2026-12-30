import { api, type Schemas } from '#lib/api/client.js';
import type { InsightEntry } from '#lib/shared/components/InsightsCard.svelte';
import { useAppState } from '#lib/shared/state/app.svelte.js';
import {
	getInitialPeriodMonth,
	getPeriodBounds,
	toDateOnly,
	toMonthKey
} from '#lib/shared/utils/dates.js';
import { createPoller } from '#lib/shared/utils/polling.svelte.js';

export class DashboardState {
	app = useAppState();
	month = $state(new Date(new Date().getFullYear(), new Date().getMonth(), 1));
	#initializedMonth = false;

	allocation = $state<Schemas['AllocationReportResponse'] | null>(null);
	comparison = $state<Schemas['AnalyticsComparisonResponse'] | null>(null);
	recentTransactions = $state<Schemas['TransactionRead'][]>([]);
	expense = $state(0);

	loading = $state(true);
	error = $state('');
	#request = 0;

	monthKey = $derived(toMonthKey(this.month));
	bounds = $derived(getPeriodBounds(this.month, this.app.settings.period_start_day));

	income = $derived(Number(this.allocation?.income ?? 0));
	balance = $derived(this.income - this.expense);

	deltaPercent = $derived(
		this.comparison?.delta_percent !== null && this.comparison?.delta_percent !== undefined
			? Math.round(Number(this.comparison.delta_percent))
			: null
	);

	daysLeft = $derived.by(() => {
		if (
			this.allocation?.remaining_days !== undefined &&
			this.allocation?.remaining_days !== null
		) {
			return this.allocation.remaining_days;
		}
		const now = new Date();
		const todayStart = new Date(now.getFullYear(), now.getMonth(), now.getDate());
		const { start, end } = this.bounds;
		const dayMs = 1000 * 60 * 60 * 24;

		if (todayStart > end) return 0;
		if (todayStart < start) {
			return Math.max(1, Math.round((end.getTime() - start.getTime()) / dayMs));
		}
		return Math.max(1, Math.ceil((end.getTime() - todayStart.getTime()) / dayMs));
	});

	dailyAllowance = $derived.by(() => {
		if (
			this.allocation?.daily_allowance !== undefined &&
			this.allocation?.daily_allowance !== null
		) {
			return Number(this.allocation.daily_allowance);
		}
		if (this.daysLeft <= 0 || this.balance <= 0) return 0;
		return Math.floor(this.balance / this.daysLeft);
	});



	insights = $derived.by<InsightEntry[]>(() => {
		const raw = this.comparison?.insights ?? [];
		return raw.map((item) => ({
			tone: item.severity === 'warning' ? 'warning' : 'success',
			icon: item.severity === 'warning' ? 'warning' : 'trend',
			label: item.title,
			caption: item.message
		}));
	});

	constructor() {
		$effect(() => {
			if (!this.app.ready) return;
			if (!this.#initializedMonth) {
				this.#initializedMonth = true;
				this.month = getInitialPeriodMonth(this.app.settings.period_start_day);
			}
			const key = this.monthKey;
			void this.load(key);
		});

		$effect(() => {
			if (!this.app.ready) return;
			return createPoller(() => this.load(this.monthKey, { silent: true }), 4000);
		});
	}

	shiftMonth = (n: number) =>
		(this.month = new Date(this.month.getFullYear(), this.month.getMonth() + n, 1));

	reload = () => {
		void this.load(this.monthKey);
	};

	load = async (monthKey = this.monthKey, { silent = false }: { silent?: boolean } = {}) => {
		if (silent && this.loading) return;
		const id = ++this.#request;
		if (!silent) {
			this.loading = true;
			this.error = '';
		}

		const { start, end } = this.bounds;
		const fromIso = start.toISOString();
		const toIso = end.toISOString();
		const fromDate = toDateOnly(start);
		const toDate = toDateOnly(end);

		try {
			const [catReport, allocation, comparison, txPage] = await Promise.all([
				api<Schemas['CategoryReport']>(
					`/reports/categories?date_from=${fromDate}&date_to=${toDate}&type=expense`
				),
				api<Schemas['AllocationReportResponse']>(`/reports/allocation?month=${monthKey}`),
				api<Schemas['AnalyticsComparisonResponse']>('/analytics/comparison').catch(() => null),
				api<Schemas['TransactionPage']>(
					`/transactions?date_from=${encodeURIComponent(fromIso)}&date_to=${encodeURIComponent(toIso)}&limit=5`
				)
			]);

			if (id !== this.#request) return;
			this.expense = Number(catReport?.total ?? 0);
			this.allocation = allocation;
			this.comparison = comparison;
			this.recentTransactions = txPage.items;
		} catch (e) {
			if (id !== this.#request) return;
			if (!silent) {
				this.error = e instanceof Error ? e.message : 'Ошибка загрузки сводки';
			}
		} finally {
			if (!silent && id === this.#request) this.loading = false;
		}
	};
}
