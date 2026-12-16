<script lang="ts">
	import { onMount } from 'svelte';
	import { flip } from 'svelte/animate';
	import { scale } from 'svelte/transition';
	import { cubicOut } from 'svelte/easing';
	import { LayoutGrid } from '@lucide/svelte';
	import Alert from '#components/Alert.svelte';
	import CategoryForm from '#components/CategoryCreateForm.svelte';
	import CategoryRow from '#components/CategoryRow.svelte';
	import EmptyState from '#components/EmptyState.svelte';
	import ListSkeleton from '#components/ListSkeleton.svelte';
	import PageHeader from '#components/PageHeader.svelte';
	import * as Card from '#lib/components/ui/card/index.js';
	import { Button } from '#lib/components/ui/button/index.js';
	import { CategoriesState } from '#lib/state/categories.svelte.js';
	import { dur } from '#lib/motion.js';

	const catState = new CategoriesState();

	onMount(() => {
		void catState.load();
	});
</script>

<svelte:head>
	<title>Категории · Spendlog</title>
</svelte:head>

<div class="grid gap-6">
	<PageHeader title="Категории" subtitle="На что вы тратите и откуда получаете деньги" />

	<Card.Root>
		<Card.Content class="grid gap-4">
			<Alert message={catState.error} />
			<CategoryForm oncreate={(name, group, icon) => catState.create(name, group, icon)} />

			{#if catState.loading}
				<ListSkeleton rows={4} />
			{:else if catState.items.length === 0 && !catState.error}
				<EmptyState
					icon={LayoutGrid}
					title="Категорий пока нет"
					description="Создайте первую в поле выше, например «Продукты» или «Транспорт»"
				>
					<Button
						onclick={() => catState.seedDefaults()}
						disabled={catState.seeding}
						variant="secondary"
					>
						{catState.seeding ? 'Добавление...' : 'Создать категории по умолчанию'}
					</Button>
				</EmptyState>
			{:else}
				<ul class="grid gap-2.5 sm:grid-cols-2">
					{#each catState.sorted as category (category.id)}
						<li
							class="rounded-xl border bg-card px-3.5 py-2.5 transition-colors select-none hover:border-primary/40 hover:bg-muted/40"
							animate:flip={{ duration: dur(250), easing: cubicOut }}
							transition:scale={{ duration: dur(200), start: 0.94, easing: cubicOut }}
						>
							<CategoryRow
								{category}
								onupdate={(name, group, icon) => catState.update(category.id, name, group, icon)}
								ondelete={() => catState.remove(category.id)}
							/>
						</li>
					{/each}
				</ul>
			{/if}
		</Card.Content>
	</Card.Root>
</div>
