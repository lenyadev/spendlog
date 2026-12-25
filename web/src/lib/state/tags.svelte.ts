import { toast } from 'svelte-sonner';
import { listTags, createTag, updateTag, deleteTag, type Tag } from '#lib/api/tags.js';
import { ApiError } from '#lib/api/errors.js';

export class TagsState {
	#items = $state<Tag[]>([]);
	#loading = $state(false);
	#error = $state('');

	get items() {
		return this.#items;
	}
	get loading() {
		return this.#loading;
	}
	get error() {
		return this.#error;
	}

	readonly sorted = $derived([...this.#items].sort((a, b) => a.name.localeCompare(b.name, 'ru')));

	async load() {
		this.#loading = true;
		this.#error = '';
		try {
			this.#items = await listTags();
		} catch {
			this.#error = 'Не удалось загрузить теги';
		} finally {
			this.#loading = false;
		}
	}

	async create(name: string) {
		const created = await createTag({ name });
		this.#items = [...this.items, created];
		toast.success('Тег добавлен');
	}

	async update(id: number, name: string) {
		const updated = await updateTag(id, { name });
		this.#items = this.#items.map((t) => (t.id === updated.id ? updated : t));
		toast.success('Тег обновлён');
	}

	async remove(id: number) {
		try {
			await deleteTag(id);
		} catch (e) {
			if (!(e instanceof ApiError && e.status === 404)) throw e;
		}
		this.#items = this.#items.filter((t) => t.id !== id);
		toast.success('Тег удалён');
	}
}
