<script lang="ts">
	import { onMount } from 'svelte';
	import { Pencil, Trash } from '@lucide/svelte';
	import Alert from '#components/Alert.svelte';
	import ConfirmDialog from '#components/ConfirmDialog.svelte';
	import LimitForm from '#components/LimitForm.svelte';
	import LimitMeter from '#components/LimitMeter.svelte';
	import PageHeader from '#components/PageHeader.svelte';
	import { Button } from '#lib/components/ui/button/index.js';
	import { Skeleton } from '#lib/components/ui/skeleton/index.js';
	import * as Card from '#lib/components/ui/card/index.js';
	import { LimitState } from '#lib/state/limit.svelte.js';
	import { formatMonth } from '#lib/dates.js';
	import { fade, slide } from 'svelte/transition';
	import { cubicOut } from 'svelte/easing';

	const limitState = new LimitState();

	let editing = $state(false);
	let deleteOpen = $state(false);
	let removing = $state(false);
	let deleteError = $state('');

	onMount(() => {
		void limitState.load();
	});

	async function handleSave(amount: string) {
		await limitState.save(amount);
		editing = false;
	}

	function askDelete() {
		deleteError = '';
		deleteOpen = true;
	}

	async function confirmDelete() {
		deleteError = '';
		removing = true;
		try {
			await limitState.remove();
			deleteOpen = false;
			editing = false;
		} catch {
			deleteError = 'Не удалось удалить лимит';
		} finally {
			removing = false;
		}
	}
</script>

<svelte:head>
	<title>Лимит · Spendlog</title>
</svelte:head>

<div class="grid gap-4 md:gap-6">
	<div class="flex flex-wrap items-start justify-between gap-4 sm:items-center">
		<PageHeader
			title="Лимит"
			subtitle={limitState.usage
				? `${formatMonth(limitState.usage.month)}: контролируйте расходы`
				: 'Контролируйте расходы в текущем месяце'}
		/>

		{#if limitState.hasLimit && !editing}
			<div in:fade={{ duration: 150 }}>
				<Button class="gap-2" variant="secondary" onclick={() => (editing = true)}>
					<Pencil class="size-4" />
					Изменить лимит
				</Button>
			</div>
		{/if}
	</div>

	<Card.Root>
		<Card.Content class="grid gap-5">
			<Alert message={limitState.error} />

			{#if limitState.loading}
				<Skeleton class="h-32 w-full rounded-xl" />
			{:else if limitState.usage}
				{#if limitState.hasLimit}
					<LimitMeter usage={limitState.usage} />
				{:else}
					<p class="text-muted-foreground text-sm">
						Лимит на {formatMonth(limitState.usage.month).toLowerCase()} пока не задан — укажите сумму,
						чтобы отслеживать остаток бюджета.
					</p>
				{/if}

				{#if !limitState.hasLimit || editing}
					<div
						class={limitState.hasLimit ? 'border-border/60 grid gap-4 border-t pt-4' : 'grid gap-4'}
						transition:slide={{ duration: 250, easing: cubicOut }}
					>
						<LimitForm
							current={limitState.usage.limit}
							onsubmit={handleSave}
							oncancel={limitState.hasLimit ? () => (editing = false) : undefined}
						/>

						{#if limitState.hasLimit}
							<div class="border-border/60 border-t pt-3">
								<Button
									type="button"
									variant="ghost"
									size="sm"
									class="text-destructive hover:text-destructive hover:bg-destructive/10 gap-2"
									onclick={askDelete}
								>
									<Trash class="size-4" />
									Удалить лимит
								</Button>
							</div>
						{/if}
					</div>
				{/if}
			{/if}
		</Card.Content>
	</Card.Root>
</div>

<ConfirmDialog
	bind:open={deleteOpen}
	title="Удалить лимит на текущий месяц?"
	description="Прогресс-бар и контроль остатка бюджета отключатся, пока вы не зададите новый лимит."
	busy={removing}
	error={deleteError}
	onconfirm={confirmDelete}
/>
