<script lang="ts">
	import { onMount } from 'svelte';
	import Alert from '#components/Alert.svelte';
	import LimitForm from '#components/LimitForm.svelte';
	import LimitMeter from '#components/LimitMeter.svelte';
	import { Skeleton } from '#lib/components/ui/skeleton/index.js';
	import * as Card from '#lib/components/ui/card/index.js';
	import { getCurrentUsage, createLimit, updateLimit, type LimitUsage } from '#lib/api/limits.js';
	import { formatMonth } from '#lib/dates.js';
	import PageHeader from '#components/PageHeader.svelte';

	let usage = $state<LimitUsage | null>(null);
	let loading = $state(true);
	let error = $state('');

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

	async function save(amount: string) {
		if (!usage) return;
		const input = { month: usage.month, amount };
		if (usage.limit === null) {
			await createLimit(input);
		} else {
			await updateLimit(input);
		}
		// обновляем цифры без спиннера, чтобы форма не пропадала
		try {
			usage = await getCurrentUsage();
		} catch {
			error = 'Лимит сохранён, но не удалось обновить данные';
		}
	}

	const hasLimit = $derived(usage !== null && usage.limit !== null);
</script>

<svelte:head>
	<title>Лимит · Spendlog</title>
</svelte:head>

<div class="grid gap-4 md:gap-6">
	<PageHeader
		title="Лимит"
		subtitle={usage
			? `${formatMonth(usage.month)}: контролируйте расходы`
			: 'Контролируйте расходы в текущем месяце'}
	/>

	<Card.Root>
		<Card.Content class="grid gap-6">
			<Alert message={error} />

			{#if loading}
				<Skeleton class="h-40 w-full" />
			{:else if usage}
				<LimitMeter {usage} />
			{/if}
		</Card.Content>
	</Card.Root>

	{#if usage}
		<Card.Root>
			<Card.Header>
				<Card.Title>
					{hasLimit ? 'Изменить лимит' : 'Установить лимит'}
				</Card.Title>
			</Card.Header>
			<Card.Content>
				<LimitForm current={usage.limit} onsubmit={save} />
			</Card.Content>
		</Card.Root>
	{/if}
</div>
