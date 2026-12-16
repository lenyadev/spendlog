import { toast } from 'svelte-sonner';
import {
	listTransactions,
	createTransaction,
	updateTransaction,
	deleteTransaction,
	type Transaction,
	type TransactionFilters,
	type TransactionInput
} from '#lib/api/transactions.js';
import { listCategories, type Category, type CategoryIcon } from '#lib/api/categories.js';
import { ApiError } from '#lib/api/errors.js';
import { SvelteMap } from 'svelte/reactivity';

export class TransactionsState {
	#items = $state<Transaction[]>([]);
	#total = $state(0);
	#categories = $state<Category[]>([]);
	#loading = $state(true);
	#error = $state('');
	#lastRequest = 0;

	get items() {
		return this.#items;
	}
	get total() {
		return this.#total;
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
	readonly categoryIcons = $derived(
		new SvelteMap<number, CategoryIcon | null>(this.#categories.map((c) => [c.id, c.icon ?? null]))
	);

	async loadCategories() {
		try {
			this.#categories = await listCategories();
		} catch {
			// без категорий в списке будут прочерки
		}
	}

	async load(filters: TransactionFilters) {
		const id = ++this.#lastRequest;
		this.#loading = true;
		this.#error = '';
		try {
			const pageData = await listTransactions(filters);
			if (id !== this.#lastRequest) return;
			this.#items = pageData.items;
			this.#total = pageData.total;
		} catch {
			if (id !== this.#lastRequest) return;
			this.#error = 'Не удалось загрузить операции';
		} finally {
			if (id === this.#lastRequest) this.#loading = false;
		}
	}

	async create(input: TransactionInput, filters: TransactionFilters) {
		await createTransaction(input);
		toast.success('Операция добавлена');
		await this.load(filters);
	}

	async update(id: number, input: TransactionInput, filters: TransactionFilters) {
		await updateTransaction(id, input);
		toast.success('Операция сохранена');
		await this.load(filters);
	}

	async remove(id: number, filters: TransactionFilters, onPageEmpty?: () => Promise<void>) {
		try {
			await deleteTransaction(id);
		} catch (e) {
			if (!(e instanceof ApiError && e.status === 404)) throw e;
		}
		toast.success('Операция удалена');

		if (this.#items.length === 1 && (filters.offset ?? 0) > 0 && onPageEmpty) {
			await onPageEmpty();
		} else {
			await this.load(filters);
		}
	}
}
