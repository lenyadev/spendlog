<script lang="ts">
	import { onMount } from 'svelte';
	import { flip } from 'svelte/animate';
	import { scale } from 'svelte/transition';
	import { cubicOut } from 'svelte/easing';
	import { Tags } from '@lucide/svelte';
	import Alert from '#components/Alert.svelte';
	import TagCreateForm from '#components/TagCreateForm.svelte';
	import TagRow from '#components/TagRow.svelte';
	import EmptyState from '#components/EmptyState.svelte';
	import ListSkeleton from '#components/ListSkeleton.svelte';
	import PageHeader from '#components/PageHeader.svelte';
	import * as Card from '#lib/components/ui/card/index.js';
	import { TagsState } from '#lib/state/tags.svelte.js';
	import { dur } from '#lib/motion.js';

	const tagsState = new TagsState();

	onMount(() => {
		void tagsState.load();
	});
</script>

<svelte:head>
	<title>Теги · Spendlog</title>
</svelte:head>

<div class="grid gap-6">
	<PageHeader title="Теги" subtitle="Гибкая группировка операций вне категорий" />

	<Card.Root>
		<Card.Content class="grid gap-4">
			<Alert message={tagsState.error} />
			<TagCreateForm oncreate={(name) => tagsState.create(name)} />

			{#if tagsState.loading}
				<ListSkeleton rows={4} />
			{:else if tagsState.items.length === 0 && !tagsState.error}
				<EmptyState
					icon={Tags}
					title="Тегов пока нет"
					description="Создайте первый в поле выше, например «кофе» или «работа»"
				/>
			{:else}
				<ul class="grid gap-2.5">
					{#each tagsState.sorted as tag (tag.id)}
						<li
							class="rounded-xl border bg-card px-3.5 py-2.5 transition-colors select-none hover:border-primary/40 hover:bg-muted/40"
							animate:flip={{ duration: dur(250), easing: cubicOut }}
						>
							<TagRow
								{tag}
								onupdate={(name) => tagsState.update(tag.id, name)}
								ondelete={() => tagsState.remove(tag.id)}
							/>
						</li>
					{/each}
				</ul>
			{/if}
		</Card.Content>
	</Card.Root>
</div>
