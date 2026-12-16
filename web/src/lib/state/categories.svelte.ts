import { toast } from 'svelte-sonner';
import { SvelteSet } from 'svelte/reactivity';
import {
	listCategories,
	createCategory,
	updateCategory,
	deleteCategory,
	createDefaultCategories,
	type Category,
	type CategoryGroup,
	type CategoryIcon
} from '#lib/api/categories.js';
import { ApiError } from '#lib/api/errors.js';
import { defaultCategories } from '#lib/constants/starterCategories.js';

const GROUP_ORDER: Record<CategoryGroup, number> = {
	needs: 0,
	wants: 1,
	future: 2
};

export class CategoriesState {
	#items = $state<Category[]>([]);
	#loading = $state(true);
	#error = $state('');
	#seeding = $state(false);

	get items() {
		return this.#items;
	}
	get loading() {
		return this.#loading;
	}
	get error() {
		return this.#error;
	}
	get seeding() {
		return this.#seeding;
	}

	readonly sorted = $derived(
		[...this.#items].sort((a, b) => {
			const orderA = a.group ? GROUP_ORDER[a.group] : 3;
			const orderB = b.group ? GROUP_ORDER[b.group] : 3;
			if (orderA !== orderB) return orderA - orderB;
			return a.name.localeCompare(b.name, 'ru');
		})
	);

	async load() {
		this.#loading = true;
		this.#error = '';
		try {
			this.#items = await listCategories();
		} catch {
			this.#error = 'Не удалось загрузить категории';
		} finally {
			this.#loading = false;
		}
	}

	async create(name: string, group: CategoryGroup | null, icon: CategoryIcon | null = null) {
		const created = await createCategory(name, group, icon);
		this.#items = [...this.#items, created];
		toast.success('Категория добавлена');
	}

	async update(
		id: number,
		name: string,
		group: CategoryGroup | null,
		icon: CategoryIcon | null = null
	) {
		const updated = await updateCategory(id, name, group, icon);
		this.#items = this.#items.map((c) => (c.id === updated.id ? updated : c));
		toast.success('Категория обновлена');
	}

	async remove(id: number) {
		try {
			await deleteCategory(id);
		} catch (e) {
			if (!(e instanceof ApiError && e.status === 404)) throw e;
		}
		this.#items = this.#items.filter((c) => c.id !== id);
		toast.success('Категория удалена');
	}

	async seedDefaults() {
		this.#seeding = true;
		const total = defaultCategories.length;
		const beforeIds = new SvelteSet(this.#items.map((c) => c.id));

		try {
			await createDefaultCategories(defaultCategories);
			await this.load();
			const created = this.#items.filter((c) => !beforeIds.has(c.id)).length;
			toast.success(`Добавлено ${created} из ${total}`);
		} catch {
			await this.load();
			const created = this.#items.filter((c) => !beforeIds.has(c.id)).length;
			toast.error(`Добавлено ${created} из ${total}, остальное не удалось`);
		} finally {
			this.#seeding = false;
		}
	}
}
