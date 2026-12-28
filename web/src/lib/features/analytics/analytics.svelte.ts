import { api, type Schemas } from '#lib/api/client.js';
import { useAppState } from '#lib/shared/state/app.svelte.js';
import {
	getInitialPeriodMonth,
	getPeriodBounds,
	toDateOnly,
	toMonthKey
} from '#lib/shared/utils/dates.js';
import type { InsightEntry } from '#lib/shared/components/InsightsCard.svelte';

export type DailyPoint = {
	day: number;
	label: string;
	amount: number;
	cumulative: number;
};

export class AnalyticsState {
	app = useAppState();
	#initializedMonth = false;

	month = $state(new Date(new Date().getFullYear(), new Date().getMonth(), 1));
	comparison = $state<Schemas['AnalyticsComparisonResponse'] | null>(null);
	categoryReport = $state<Schemas['CategoryReport'] | null>(null);
	allocation = $state<Schemas['AllocationReportResponse'] | null>(null);
	transactions = $state<Schemas['TransactionRead'][]>([]);

	loading = $state(true);
	error = $state('');
	#request = 0;

	startDay = $derived(this.app.ready ? this.app.settings.period_start_day : undefined);
	settings = $derived(this.app.settings);
	categories = $derived(this.app.categories);
	monthKey = $derived(toMonthKey(this.month));
	bounds = $derived(getPeriodBounds(this.month, this.app.settings.period_start_day));

	periodStart = $derived(this.bounds.start);
	periodEnd = $derived(this.bounds.end);

	currentSpent = $derived(
		Number(this.comparison?.current_amount ?? this.categoryReport?.total ?? 0)
	);
	previousSpent = $derived(Number(this.comparison?.previous_amount ?? 0));
	deltaAmount = $derived(Number(this.comparison?.delta_amount ?? 0));
	deltaPercent = $derived(
		this.comparison?.delta_percent !== null && this.comparison?.delta_percent !== undefined
			? Math.round(Number(this.comparison.delta_percent))
			: null
	);
	periodIncome = $derived(Number(this.allocation?.income ?? 0));

	dailySeries = $derived.by<DailyPoint[]>(() => {
		const { start, end } = this.bounds;
		const dayMs = 1000 * 60 * 60 * 24;
		const totalDays = Math.max(1, Math.round((end.getTime() - start.getTime()) / dayMs));

		const buckets = new Map<number, number>();
		for (const tx of this.transactions) {
			if (tx.type !== 'expense') continue;
			const d = new Date(tx.date);
			const idx = Math.floor((d.getTime() - start.getTime()) / dayMs) + 1;
			if (idx >= 1 && idx <= totalDays) {
				buckets.set(idx, (buckets.get(idx) ?? 0) + Number(tx.amount));
			}
		}

		const points: DailyPoint[] = [];
		let cumulative = 0;
		for (let i = 1; i <= totalDays; i++) {
			const amount = buckets.get(i) ?? 0;
			cumulative += amount;
			const dateObj = new Date(start.getTime() + (i - 1) * dayMs);
			points.push({
				day: i,
				label: dateObj.toLocaleDateString('ru-RU', { day: 'numeric', month: 'short' }),
				amount,
				cumulative
			});
		}
		return points;
	});

	insightEntries = $derived.by<InsightEntry[]>(() => {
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
	}

	categoryById = (id: number) => this.app.categoryById(id);

	#fail(e: unknown) {
		this.error = e instanceof Error ? e.message : 'Ошибка загрузки аналитики';
	}

	load = async (monthKey = this.monthKey) => {
		const id = ++this.#request;
		this.loading = true;
		this.error = '';

		const { start, end } = this.bounds;
		const fromIso = start.toISOString();
		const toIso = end.toISOString();
		const fromDate = toDateOnly(start);
		const toDate = toDateOnly(end);

		try {
			const [comparison, catReport, allocation, txPage] = await Promise.all([
				api<Schemas['AnalyticsComparisonResponse']>('/analytics/comparison').catch(() => null),
				api<Schemas['CategoryReport']>(
					`/reports/categories?date_from=${fromDate}&date_to=${toDate}&type=expense`
				),
				api<Schemas['AllocationReportResponse']>(`/reports/allocation?month=${monthKey}`),
				api<Schemas['TransactionPage']>(
					`/transactions?date_from=${encodeURIComponent(fromIso)}&date_to=${encodeURIComponent(toIso)}&type=expense&limit=100`
				)
			]);

			if (id !== this.#request) return;
			this.comparison = comparison;
			this.categoryReport = catReport;
			this.allocation = allocation;
			this.transactions = txPage.items;
		} catch (e) {
			if (id !== this.#request) return;
			this.#fail(e);
		} finally {
			if (id === this.#request) this.loading = false;
		}
	};

	balance = $derived(this.periodIncome - this.currentSpent);

	dailyPace = $derived.by(() => {
		const { start, end } = this.bounds;
		const now = new Date();
		const dayMs = 1000 * 60 * 60 * 24;
		const totalDays = Math.max(1, Math.round((end.getTime() - start.getTime()) / dayMs));
		const elapsedDays =
			now < start
				? 1
				: now > end
					? totalDays
					: Math.max(1, Math.ceil((now.getTime() - start.getTime()) / dayMs));
		return Math.round(this.currentSpent / elapsedDays);
	});

	previousPace = $derived.by(() => {
		if (!this.comparison || this.previousSpent <= 0) return null;
		const start = new Date(this.comparison.previous_period_start);
		const end = new Date(this.comparison.previous_period_end);
		const dayMs = 1000 * 60 * 60 * 24;
		const days = Math.max(1, Math.round((end.getTime() - start.getTime()) / dayMs));
		return Math.round(this.previousSpent / days);
	});

	paceDeltaPercent = $derived.by(() => {
		if (!this.previousPace || this.previousPace <= 0) return null;
		return Math.round(((this.dailyPace - this.previousPace) / this.previousPace) * 100);
	});

	previousMonthGenitive = $derived.by(() => {
		const prev = new Date(this.month.getFullYear(), this.month.getMonth() - 1, 1);
		const months = [
			'январе',
			'феврале',
			'марте',
			'апреле',
			'мае',
			'июне',
			'июле',
			'августе',
			'сентябре',
			'октябре',
			'ноябре',
			'декабре'
		];
		return months[prev.getMonth()];
	});
}
