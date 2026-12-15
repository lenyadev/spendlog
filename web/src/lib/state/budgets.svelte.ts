import { SvelteSet } from 'svelte/reactivity';
import {
	deleteCategoryBudget,
	deleteOverallBudget,
	getBudgetsOverview,
	putCategoryBudget,
	putOverallBudget,
	type BudgetLimitItem,
	type BudgetsOverview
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

	async saveOverall(amount: string) {
		const saved = await putOverallBudget({ amount }, this.month ?? undefined);
		if (this.#overview) {
			this.#overview = { ...this.#overview, overall: saved };
		}
	}

	async removeOverall() {
		await deleteOverallBudget(this.month ?? undefined);
		if (this.#overview) {
			this.#overview = { ...this.#overview, overall: null };
		}
	}

	async saveCategory(categoryId: number, amount: string) {
		const saved = await putCategoryBudget(categoryId, { amount }, this.month ?? undefined);
		if (!this.#overview) return;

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
	}

	async removeCategory(categoryId: number) {
		await deleteCategoryBudget(categoryId, this.month ?? undefined);
		if (!this.#overview) return;
		this.#overview = {
			...this.#overview,
			categories: this.#overview.categories.filter((item) => item.category_id !== categoryId)
		};
	}
}
