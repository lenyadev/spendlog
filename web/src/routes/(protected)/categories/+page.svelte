<script lang="ts">
	import { scale } from 'svelte/transition';
	import { cubicOut } from 'svelte/easing';
	import { onMount } from 'svelte';
	import Alert from '#components/Alert.svelte';
	import CategoryForm from '#components/CategoryForm.svelte';
	import CategoryRow from '#components/CategoryRow.svelte';
	import * as Card from '#lib/components/ui/card/index.js';
	import {
		listCategories,
		createCategory,
		renameCategory,
		deleteCategory,
		createDefaultCategories,
		type Category
	} from '#lib/api/categories.js';
	import { ApiError } from '#lib/api/errors.js';
	import { LayoutGrid } from '@lucide/svelte';
	import EmptyState from '#components/EmptyState.svelte';
	import ListSkeleton from '#components/ListSkeleton.svelte';
	import PageHeader from '#components/PageHeader.svelte';
	import { toast } from 'svelte-sonner';
	import { flip } from 'svelte/animate';
	import { slide } from 'svelte/transition';
	import { dur } from '#lib/motion.js';
	import { Button } from '#lib/components/ui/button/index.js';
	import { defaultCategories } from '#lib/starterCategories.js';

	let categories = $state<Category[]>([]);
	let loading = $state(true);
	let error = $state('');
	let seeding = $state(false);

	async function load() {
		loading = true;
		error = '';
		try {
			categories = await listCategories();
		} catch {
			error = 'Не удалось загрузить категории';
		} finally {
			loading = false;
		}
	}

	async function seedDefaultCategories() {
		seeding = true;
		const total = defaultCategories.length;
		const beforeIds = new Set(categories.map((c) => c.id));

		try {
			await createDefaultCategories(defaultCategories);
			await load();
			const created = categories.filter((c) => !beforeIds.has(c.id)).length;
			toast.success(`Добавлено ${created} из ${total}`);
		} catch {
			await load();
			const created = categories.filter((c) => !beforeIds.has(c.id)).length;
			toast.error(`Добавлено ${created} из ${total}, остальное не удалось`);
		} finally {
			seeding = false;
		}
	}

	async function create(name: string) {
		const created = await createCategory(name);
		categories = [...categories, created];
		toast.success('Категория добавлена');
	}

	async function rename(id: number, name: string) {
		const updated = await renameCategory(id, name);
		categories = categories.map((c) => (c.id === updated.id ? updated : c));
		toast.success('Категория переименована');
	}

	async function remove(id: number) {
		try {
			await deleteCategory(id);
		} catch (e) {
			if (!(e instanceof ApiError && e.status === 404)) throw e;
		}
		categories = categories.filter((c) => c.id !== id);
		toast.success('Категория удалена');
	}
	onMount(load);
</script>

<svelte:head>
	<title>Категории · Spendlog</title>
</svelte:head>

<div class="grid gap-6">
	<PageHeader title="Категории" subtitle="На что вы тратите и откуда получаете деньги" />

	<Card.Root>
		<Card.Content class="grid gap-4">
			<Alert message={error} />
			<CategoryForm oncreate={create} />

			{#if loading}
				<ListSkeleton rows={4} />
			{:else if categories.length === 0 && !error}
				<EmptyState
					icon={LayoutGrid}
					title="Категорий пока нет"
					description="Создайте первую в поле выше, например «Продукты» или «Транспорт»"
				>
					<Button onclick={seedDefaultCategories} disabled={seeding} variant="secondary">
						{seeding ? 'Добавление...' : 'Создать категории по умолчанию'}
					</Button>
				</EmptyState>
			{:else}
				<ul class="grid gap-2.5 sm:grid-cols-2 lg:grid-cols-3">
					{#each categories as category (category.id)}
						<li
							class="bg-card hover:border-primary/40 hover:bg-muted/40 rounded-xl border px-3.5 py-2.5 transition-colors select-none"
							animate:flip={{ duration: dur(250), easing: cubicOut }}
							transition:scale={{ duration: dur(200), start: 0.94, easing: cubicOut }}
						>
							<CategoryRow
								{category}
								onrename={(name) => rename(category.id, name)}
								ondelete={() => remove(category.id)}
							/>
						</li>
					{/each}
				</ul>
			{/if}
		</Card.Content>
	</Card.Root>
</div>
