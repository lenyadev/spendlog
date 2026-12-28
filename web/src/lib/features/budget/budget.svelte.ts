import { api, type Schemas } from '#lib/api/client.js';
import { money } from '#lib/shared/utils/format.js';
import { useAppState } from '#lib/shared/state/app.svelte.js';
import { toast } from '#lib/shared/state/toast.svelte.js';
import { getInitialPeriodMonth, toMonthKey } from '#lib/shared/utils/dates.js';
import type { InsightEntry } from '#lib/shared/components/InsightsCard.svelte';

export class BudgetState {
	app = useAppState();
	#initializedMonth = false;

	month = $state(new Date(new Date().getFullYear(), new Date().getMonth(), 1));
	overview = $state<Schemas['BudgetsOverview'] | null>(null);
	allocation = $state<Schemas['AllocationReportResponse'] | null>(null);

	loading = $state(true);
	error = $state('');
	#request = 0;

	startDay = $derived(this.app.ready ? this.app.settings.period_start_day : undefined);
	settings = $derived(this.app.settings);
	categories = $derived(this.app.categories);
	monthKey = $derived(toMonthKey(this.month));

	totalSpent = $derived.by(() => {
		if (this.overview?.overall) return Number(this.overview.overall.spent);
		if (this.allocation) {
			const allocated = this.allocation.groups.reduce((acc, g) => acc + Number(g.amount), 0);
			return allocated + Number(this.allocation.unallocated_amount);
		}
		return (this.overview?.categories ?? []).reduce((acc, c) => acc + Number(c.spent), 0);
	});

	totalLimit = $derived(
		this.overview?.overall ? Number(this.overview.overall.effective_limit) : null
	);

	totalRemaining = $derived(
		this.overview?.overall ? Number(this.overview.overall.remaining) : null
	);

	insights = $derived.by<InsightEntry[]>(() => {
		const list: InsightEntry[] = [];
		const overall = this.overview?.overall;
		const cats = this.overview?.categories ?? [];

		if (overall) {
			const pct = Math.round(Number(overall.percent_used));
			const rem = Number(overall.remaining);

			if (rem < 0) {
				list.push({
					tone: 'warning',
					icon: 'warning',
					label: 'Лимит превышен',
					metric: `−${money(Math.abs(rem))}`,
					caption: `Использовано ${pct}% от месячного бюджета`
				});
			} else if (pct >= 80) {
				list.push({
					tone: 'warning',
					icon: 'warning',
					label: 'Лимит почти исчерпан',
					metric: `${pct}%`,
					caption: `Осталось ${money(rem)} до конца периода`
				});
			} else {
				list.push({
					tone: 'success',
					icon: 'check',
					label: 'В рамках бюджета',
					metric: `${pct}%`,
					caption: `Осталось ${money(rem)} из ${money(Number(overall.effective_limit))}`
				});
			}

			const start = new Date(overall.period_start);
			const end = new Date(overall.period_end);
			const now = new Date();
			const dayMs = 1000 * 60 * 60 * 24;

			const totalDays = Math.max(1, Math.round((end.getTime() - start.getTime()) / dayMs));
			const elapsedDays = Math.min(
				totalDays,
				Math.max(1, Math.ceil((now.getTime() - start.getTime()) / dayMs))
			);
			const remainingDays = Math.max(1, Math.ceil((end.getTime() - now.getTime()) / dayMs));

			if (rem > 0) {
				const dailyBudget = Math.floor(rem / remainingDays);
				list.push({
					tone: 'success',
					icon: 'pace',
					label: 'Можно тратить в день',
					metric: `${money(dailyBudget)}`,
					caption: `На оставшиеся ${remainingDays} дн. периода`
				});
			}

			const dailyPace = Math.round(this.totalSpent / elapsedDays);
			const projected = dailyPace * totalDays;
			const limit = Number(overall.effective_limit);

			list.push({
				tone: projected <= limit ? 'success' : 'warning',
				icon: 'trend',
				label: 'Текущий темп',
				metric: `${money(dailyPace)} / день`,
				caption:
					projected <= limit
						? 'Прогноз укладывается в лимит месяца'
						: `Прогноз к концу периода — ~${money(projected)}`
			});
		}

		const topCat = [...cats]
			.filter((c) => Number(c.spent) > 0)
			.sort((a, b) => Number(b.spent) - Number(a.spent))[0];

		if (topCat && this.totalSpent > 0) {
			const share = Math.round((Number(topCat.spent) / this.totalSpent) * 100);
			list.push({
				tone: 'info',
				icon: 'trend',
				label: `Топ трат: ${topCat.category_name ?? 'Категория'}`,
				metric: `${share}%`,
				caption: `${money(Number(topCat.spent))} от всех расходов периода`
			});
		}

		return list;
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

	categoryById = (id: number | null) => this.app.categoryById(id);

	#fail(e: unknown) {
		this.error = e instanceof Error ? e.message : 'Ошибка загрузки бюджета';
	}

	load = async (monthKey = this.monthKey) => {
		const id = ++this.#request;
		this.loading = true;
		this.error = '';
		try {
			const [overview, allocation] = await Promise.all([
				api<Schemas['BudgetsOverview']>(`/budgets?month=${monthKey}`),
				api<Schemas['AllocationReportResponse']>(`/reports/allocation?month=${monthKey}`)
			]);
			if (id !== this.#request) return;
			this.overview = overview;
			this.allocation = allocation;
		} catch (e) {
			if (id !== this.#request) return;
			this.#fail(e);
		} finally {
			if (id === this.#request) this.loading = false;
		}
	};

	upsertOverall = async (amount: string, rollover: boolean) => {
		await api('/budgets/overall', {
			method: 'PUT',
			body: JSON.stringify({ amount, period_type: 'month', rollover })
		});
		toast.success('Общий лимит сохранён');
		await this.load();
	};

	deleteOverall = async () => {
		try {
			await api('/budgets/overall', { method: 'DELETE' });
			toast.success('Общий лимит удалён');
			await this.load();
		} catch (e) {
			toast.error(e instanceof Error ? e.message : 'Не удалось удалить лимит');
		}
	};

	upsertCategoryLimit = async (categoryId: number, amount: string, rollover: boolean) => {
		await api(`/budgets/categories/${categoryId}`, {
			method: 'PUT',
			body: JSON.stringify({ amount, period_type: 'month', rollover })
		});
		toast.success('Лимит категории сохранён');
		await this.load();
	};

	deleteCategoryLimit = async (categoryId: number) => {
		try {
			await api(`/budgets/categories/${categoryId}`, { method: 'DELETE' });
			toast.success('Лимит категории удалён');
			await this.load();
		} catch (e) {
			toast.error(e instanceof Error ? e.message : 'Не удалось удалить лимит');
		}
	};

	createCustomLimit = async (payload: {
		category_id: number | null;
		amount: string;
		start_date: string;
		end_date: string;
	}) => {
		await api('/budgets/custom', {
			method: 'POST',
			body: JSON.stringify(payload)
		});
		toast.success('Лимит на период создан');
		await this.load();
	};

	deleteLimitById = async (limitId: number) => {
		try {
			await api(`/budgets/${limitId}`, { method: 'DELETE' });
			toast.success('Лимит удалён');
			await this.load();
		} catch (e) {
			toast.error(e instanceof Error ? e.message : 'Не удалось удалить лимит');
		}
	};
}
