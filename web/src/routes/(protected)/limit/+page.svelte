<script lang="ts">
	import { onMount } from 'svelte';
	import { Pencil } from '@lucide/svelte';
	import Alert from '#components/Alert.svelte';
	import LimitForm from '#components/LimitForm.svelte';
	import LimitMeter from '#components/LimitMeter.svelte';
	import { Button } from '#lib/components/ui/button/index.js';
	import { Skeleton } from '#lib/components/ui/skeleton/index.js';
	import * as Card from '#lib/components/ui/card/index.js';
	import { getCurrentUsage, createLimit, updateLimit, type LimitUsage } from '#lib/api/limits.js';
	import { formatMonth } from '#lib/dates.js';
	import { toast } from 'svelte-sonner';
	import PageHeader from '#components/PageHeader.svelte';
	import { fade, slide } from 'svelte/transition';
	import { cubicOut } from 'svelte/easing';

	let usage = $state<LimitUsage | null>(null);
	let loading = $state(true);
	let error = $state('');
	let editing = $state(false);

	async function load() {
		loading = true;
		error = '';
		try {
			usage = await getCurrentUsage();
		} catch {
			error = 'Не удалось загрузить лимит';
		} finally {
			loading = false;
		}
	}

	onMount(load);

	const hasLimit = $derived(usage !== null && usage.limit !== null);

	async function save(amount: string) {
		if (!usage) return;
		const input = { month: usage.month, amount };
		if (usage.limit === null) {
			await createLimit(input);
		} else {
			await updateLimit(input);
		}
		try {
			usage = await getCurrentUsage();
			editing = false;
			toast.success('Лимит сохранён');
		} catch {
			error = 'Лимит сохранён, но не удалось обновить данные';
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
			subtitle={usage
				? `${formatMonth(usage.month)}: контролируйте расходы`
				: 'Контролируйте расходы в текущем месяце'}
		/>

		{#if hasLimit && !editing}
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
			<Alert message={error} />

			{#if loading}
				<Skeleton class="h-32 w-full" />
			{:else if usage}
				{#if hasLimit}
					<LimitMeter {usage} />
				{:else}
					<p class="text-muted-foreground text-sm">
						Лимит на {formatMonth(usage.month).toLowerCase()} пока не задан — укажите сумму, чтобы отслеживать
						остаток бюджета.
					</p>
				{/if}

				{#if !hasLimit || editing}
					<div
						class={hasLimit ? 'border-border/60 border-t pt-4' : ''}
						transition:slide={{ duration: 250, easing: cubicOut }}
					>
						<LimitForm
							current={usage.limit}
							onsubmit={save}
							oncancel={hasLimit ? () => (editing = false) : undefined}
						/>
					</div>
				{/if}
			{/if}
		</Card.Content>
	</Card.Root>
</div>
