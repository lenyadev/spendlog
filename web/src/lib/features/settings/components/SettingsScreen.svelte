<script lang="ts">
	import { crossfade } from 'svelte/transition';
	import { cubicOut } from 'svelte/easing';
	import { SettingsState } from '../settings.svelte.js';
	import GeneralSettingsTab from './GeneralSettingsTab.svelte';
	import CategoriesTagsTab from './CategoriesTagsTab.svelte';
	import AutomationTab from './AutomationTab.svelte';
	import TelegramIntegrationCard from './TelegramIntegrationCard.svelte';
	import IntegrationsTab from './IntegrationsTab.svelte';

	const st = new SettingsState();
	let tab = $state<'general' | 'categories' | 'automation' | 'integrations'>('general');

	const [send, receive] = crossfade({
		duration: 240,
		easing: cubicOut
	});

	const tabs = [
		{ id: 'general' as const, label: 'Бюджет и профиль' },
		{ id: 'categories' as const, label: 'Категории и теги' },
		{ id: 'automation' as const, label: 'Шаблоны и автоплатежи' },
		{ id: 'integrations' as const, label: 'Интеграции' }
	];
</script>

<div class="flex flex-col gap-7">
	<header>
		<h1 class="text-4xl font-bold tracking-tight text-foreground">Настройки</h1>
		<p class="mt-1.5 text-base text-muted-foreground">
			Параметры расчётного периода, категории, теги и автоматизация
		</p>
	</header>

	<div class="apple-glass inline-flex w-fit rounded-2xl p-1.5">
		{#each tabs as item (item.id)}
			{@const active = tab === item.id}
			<button
				type="button"
				onclick={() => (tab = item.id)}
				class={[
					'relative rounded-xl px-5 py-2.5 text-[15px] font-semibold transition-colors',
					active ? 'text-accent-foreground' : 'text-muted-foreground hover:text-foreground'
				]}
			>
				{#if active}
					<span
						in:receive={{ key: 'settings-tab' }}
						out:send={{ key: 'settings-tab' }}
						class="pointer-events-none absolute inset-0 -z-10 rounded-xl bg-accent/85 shadow-xs"
					></span>
				{/if}
				<span>{item.label}</span>
			</button>
		{/each}
	</div>

	{#key tab}
		<div class="apple-page-enter">
			{#if tab === 'general'}
				<GeneralSettingsTab state={st} />
			{:else if tab === 'categories'}
				<CategoriesTagsTab state={st} />
			{:else if tab === 'automation'}
				<AutomationTab state={st} />
			{:else}
				<IntegrationsTab state={st} />
			{/if}
		</div>
	{/key}
</div>
