import { SvelteSet } from 'svelte/reactivity';
import {
	deleteBudgetById,
	deleteCategoryBudget,
	deleteOverallBudget,
	getBudgetsOverview,
	postCustomBudget,
	putCategoryBudget,
	putOverallBudget,
	type BudgetLimitInput,
	type BudgetLimitItem,
	type BudgetsOverview,
	type CustomBudgetInput
} from '#lib/api/budgets.js';
import { listCategories, type Category } from '#lib/api/categories.js';
import { ApiError } from '#lib/api/errors.js';

export class BudgetsState {
	#overview = $state<BudgetsOverview | null>(null);
	#categories = $state<Category[]>([]);
	#loading = $state(false);
	#error = $state('');
	#lastRequest = 0;

	get overview() {
		return this.#overview;
	}

	get month() {
		return this.#overview?.month ?? null;
	}

	get overall() {
		return this.#overview?.overall ?? null;
	}

	get hasOverallLimit() {
		return this.#overview?.overall !== null && this.#overview?.overall !== undefined;
	}

	get categoryLimits(): BudgetLimitItem[] {
		return this.#overview?.categories ?? [];
	}

	get flexibleLimits(): BudgetLimitItem[] {
		return this.#overview?.flexible ?? [];
	}

	get availableCategories(): Category[] {
		const usedIds = new SvelteSet(
			this.categoryLimits.map((item) => item.category_id).filter((id): id is number => id !== null)
		);
		return this.#categories.filter((cat) => !usedIds.has(cat.id));
	}

	get loading() {
		return this.#loading;
	}

	get error() {
		return this.#error;
	}

	get categories(): Category[] {
		return this.#categories;
	}

	async load(month?: string) {
		const reqId = ++this.#lastRequest;
		this.#loading = true;
		this.#error = '';
		try {
			const [overview, categories] = await Promise.all([
				getBudgetsOverview(month),
				listCategories()
			]);
			if (reqId !== this.#lastRequest) return;
			this.#overview = overview;
			this.#categories = categories;
		} catch (e) {
			if (reqId !== this.#lastRequest) return;
			this.#error = e instanceof ApiError ? e.message : 'Не удалось загрузить бюджеты';
		} finally {
			if (reqId === this.#lastRequest) {
				this.#loading = false;
			}
		}
	}

	async saveOverall(input: BudgetLimitInput) {
		const saved = await putOverallBudget(input, this.month ?? undefined);
		if (!this.#overview) return;

		if (saved.period_type === 'month') {
			this.#overview = { ...this.#overview, overall: saved };
		} else {
			this.#upsertFlexible(saved);
		}
	}

	async removeOverall() {
		await deleteOverallBudget(this.month ?? undefined);
		if (this.#overview) {
			this.#overview = { ...this.#overview, overall: null };
		}
	}

	async saveCategory(categoryId: number, input: BudgetLimitInput) {
		const saved = await putCategoryBudget(categoryId, input, this.month ?? undefined);
		if (!this.#overview) return;

		if (saved.period_type === 'month') {
			const existingIdx = this.#overview.categories.findIndex(
				(item) => item.category_id === categoryId
			);
			const nextCategories = [...this.#overview.categories];
			if (existingIdx >= 0) {
				nextCategories[existingIdx] = saved;
			} else {
				nextCategories.push(saved);
			}
			this.#overview = { ...this.#overview, categories: nextCategories };
		} else {
			this.#upsertFlexible(saved);
		}
	}

	async createCustom(input: CustomBudgetInput) {
		const saved = await postCustomBudget(input);
		if (!this.#overview) return;
		this.#upsertFlexible(saved);
	}

	async removeCategory(categoryId: number) {
		await deleteCategoryBudget(categoryId, this.month ?? undefined);
		if (!this.#overview) return;
		this.#overview = {
			...this.#overview,
			categories: this.#overview.categories.filter((item) => item.category_id !== categoryId)
		};
	}

	async removeFlexible(limitId: number) {
		await deleteBudgetById(limitId);
		if (!this.#overview) return;
		this.#overview = {
			...this.#overview,
			flexible: (this.#overview.flexible ?? []).filter((item) => item.id !== limitId)
		};
	}

	#upsertFlexible(saved: BudgetLimitItem) {
		if (!this.#overview) return;
		const current = this.#overview.flexible ?? [];
		const idx = current.findIndex((item) => item.id === saved.id);
		const next = [...current];
		if (idx >= 0) {
			next[idx] = saved;
		} else {
			next.push(saved);
		}
		this.#overview = { ...this.#overview, flexible: next };
	}
}
