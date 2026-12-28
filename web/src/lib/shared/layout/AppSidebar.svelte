<script lang="ts">
	import { page } from '$app/state';
	import { fade } from 'svelte/transition';
	import { toggleMode, mode } from 'mode-watcher';
	import {
		House,
		ArrowLeftRight,
		ChartPie,
		Target,
		ChartColumn,
		Moon,
		ChevronRight
	} from '@lucide/svelte';
	import Logo from '#lib/shared/components/Logo.svelte';

	interface Props {
		userName?: string;
	}

	let { userName = 'Профиль' }: Props = $props();

	const mainItems = [
		{ href: '/dashboard', label: 'Главная', icon: House },
		{ href: '/transactions', label: 'Операции', icon: ArrowLeftRight },
		{ href: '/budget', label: 'Бюджет', icon: ChartPie },
		{ href: '/goals', label: 'Цели', icon: Target },
		{ href: '/analytics', label: 'Аналитика', icon: ChartColumn }
	];

	const isDark = $derived(mode.current === 'dark');
	const settingsActive = $derived(page.url.pathname.startsWith('/settings'));
	const initial = $derived(userName.trim().charAt(0).toUpperCase() || 'П');
</script>

<aside
	class="apple-glass-sidebar sticky top-0 flex h-dvh w-64 shrink-0 flex-col px-4 py-6 select-none"
>
	<a href="/dashboard" class="mb-8 px-2">
		<Logo size="lg" />
	</a>

	<nav class="flex flex-col gap-1.5">
		{#each mainItems as { href, label, icon: Icon } (href)}
			{@const active = page.url.pathname.startsWith(href)}
			<a
				{href}
				aria-current={active ? 'page' : undefined}
				class={[
					'relative flex items-center gap-3.5 rounded-xl px-3.5 py-3 text-base transition-colors',
					active
						? 'font-semibold text-sidebar-accent-foreground'
						: 'font-medium text-sidebar-foreground/75 hover:bg-foreground/5 hover:text-foreground'
				]}
			>
				{#if active}
					<span
						transition:fade={{ duration: 150 }}
						class="pointer-events-none absolute inset-0 -z-10 rounded-xl border border-primary/20 bg-sidebar-accent/85 shadow-xs"
					></span>
				{/if}

				<Icon class="size-5 shrink-0" />
				<span>{label}</span>
			</a>
		{/each}
	</nav>

	<div class="mt-auto flex flex-col gap-3 pt-4">
		<button
			type="button"
			onclick={toggleMode}
			role="switch"
			aria-checked={isDark}
			class="flex w-full items-center justify-between rounded-xl px-3.5 py-2.5 text-[15px] font-medium text-sidebar-foreground transition-colors hover:bg-foreground/5 hover:text-foreground"
		>
			<span class="flex items-center gap-3">
				<Moon class="size-4.5 text-muted-foreground" />
				<span>Тёмная тема</span>
			</span>

			<span
				class={[
					'relative inline-flex h-6 w-10 shrink-0 items-center rounded-full transition-colors',
					isDark ? 'bg-primary' : 'bg-muted-foreground/30'
				]}
			>
				<span
					class={[
						'ease-apple inline-block size-4 rounded-full bg-white shadow transition-transform duration-200',
						isDark ? 'translate-x-5' : 'translate-x-1'
					]}
				></span>
			</span>
		</button>

		<a
			href="/settings"
			aria-current={settingsActive ? 'page' : undefined}
			class={[
				'relative flex items-center justify-between rounded-xl px-3 py-2.5 transition-colors',
				settingsActive ? 'text-sidebar-accent-foreground' : 'hover:bg-foreground/5'
			]}
		>
			{#if settingsActive}
				<span
					transition:fade={{ duration: 150 }}
					class="pointer-events-none absolute inset-0 -z-10 rounded-xl border border-primary/20 bg-sidebar-accent/85 shadow-xs"
				></span>
			{/if}

			<div class="flex min-w-0 items-center gap-3">
				<div
					class="flex size-9 shrink-0 items-center justify-center rounded-full bg-secondary/80 text-sm font-bold text-foreground"
				>
					{initial}
				</div>
				<span class="truncate text-[15px] font-semibold text-foreground">{userName}</span>
			</div>
			<ChevronRight class="size-4.5 shrink-0 text-muted-foreground" />
		</a>
	</div>
</aside>
