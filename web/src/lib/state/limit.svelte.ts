import { toast } from 'svelte-sonner';
import {
	getCurrentUsage,
	createLimit,
	updateLimit,
	deleteCurrentLimit,
	type LimitUsage
} from '#lib/api/limits.js';
import { ApiError } from '#lib/api/errors.js';

export class LimitState {
	#usage = $state<LimitUsage | null>(null);
	#loading = $state(true);
	#error = $state('');

	get usage() {
		return this.#usage;
	}
	get loading() {
		return this.#loading;
	}
	get error() {
		return this.#error;
	}

	readonly hasLimit = $derived(this.#usage !== null && this.#usage.limit !== null);

	async load() {
		this.#loading = true;
		this.#error = '';
		try {
			this.#usage = await getCurrentUsage();
		} catch {
			this.#error = 'Не удалось загрузить лимит';
		} finally {
			this.#loading = false;
		}
	}

	async save(amount: string) {
		if (!this.#usage) return;
		const input = { month: this.#usage.month, amount };

		if (this.#usage.limit === null) {
			await createLimit(input);
		} else {
			await updateLimit(input);
		}

		try {
			this.#usage = await getCurrentUsage();
			toast.success('Лимит сохранён');
		} catch {
			this.#error = 'Лимит сохранён, но не удалось обновить данные';
		}
	}

	async remove() {
		try {
			await deleteCurrentLimit();
		} catch (e) {
			if (!(e instanceof ApiError && e.status === 404)) throw e;
		}

		try {
			this.#usage = await getCurrentUsage();
			toast.success('Лимит удалён');
		} catch {
			this.#error = 'Лимит удалён, но не удалось обновить данные';
		}
	}
}
