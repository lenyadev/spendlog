<script lang="ts">
	import {
		ArrowLeftRight,
		LayoutGrid,
		LogOut,
		Menu,
		X,
		Gauge,
		ChartColumn,
		House
	} from '@lucide/svelte';
	import { Button } from '#lib/components/ui/button/index.js';
	import { accessToken } from '#lib/stores/auth.js';
	import { logout } from '#lib/api/auth.js';
	import Logo from '#components/Logo.svelte';
	import ThemeToggle from '#components/ThemeToggle.svelte';
	import { Toaster } from '#lib/components/ui/sonner/index.js';
	import { page } from '$app/state';
	import '../app.css';
	import { resolve } from '$app/paths';
	import '#lib/stores/theme.js';

	let { children } = $props();

	const nav = [
		{ href: resolve('/(protected)/dashboard'), label: 'Главная', icon: House },
		{ href: resolve('/(protected)/transactions'), label: 'Операции', icon: ArrowLeftRight },
		{ href: resolve('/(protected)/categories'), label: 'Категории', icon: LayoutGrid },
		{ href: resolve('/(protected)/limit'), label: 'Лимит', icon: Gauge },
		{ href: resolve('/(protected)/analytics'), label: 'Аналитика', icon: ChartColumn }
	];

	let menuOpen = $state(false);

	const isActive = (href: string) =>
		href === '/' ? page.url.pathname === '/' : page.url.pathname.startsWith(href);

	$effect(() => {
		if (page.url.pathname) menuOpen = false;
	});

	const guestRoutes = [
		resolve('/(guest)/login'),
		resolve('/(guest)/register'),
		resolve('/(guest)/landing')
	];

	const showAppChrome = $derived(
		Boolean($accessToken) && !guestRoutes.some((route) => page.url.pathname.startsWith(route))
	);
</script>

{#snippet navLinks()}
	<nav class="grid gap-1" aria-label="Основное меню">
		{#each nav as item (item.href)}
			<a
				href={item.href}
				aria-current={isActive(item.href) ? 'page' : undefined}
				class="flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors {isActive(
					item.href
				)
					? 'bg-primary/10 text-primary'
					: 'text-muted-foreground hover:bg-muted hover:text-foreground'}"
			>
				<item.icon class="size-5" />
				{item.label}
			</a>
		{/each}
	</nav>
{/snippet}

<div class="bg-background flex min-h-screen flex-col md:flex-row">
	{#if showAppChrome}
		<!-- Сайдбар (только для авторизованных) -->
		<aside
			aria-label="Боковое меню"
			class="bg-card/80 z-20 hidden w-60 flex-col overflow-y-auto border-r p-4 backdrop-blur-xl md:fixed md:inset-y-0 md:left-0 md:flex"
		>
			<a
				href={resolve('/(protected)/dashboard')}
				class="text-primary mb-6 flex items-center gap-2 px-3 text-xl font-semibold"
			>
				<Logo class="size-6" />
				Spendlog
			</a>
			{@render navLinks()}
			<div class="mt-auto grid gap-1">
				<ThemeToggle labeled />
				<Button variant="ghost" class="text-muted-foreground justify-start gap-3" onclick={logout}>
					<LogOut class="size-5" />
					Выйти
				</Button>
			</div>
		</aside>
	{/if}

	<!-- Основной контейнер контента -->
	<div
		class="relative flex min-w-0 flex-1 flex-col overflow-hidden {showAppChrome ? 'md:pl-60' : ''}"
	>
		<!-- ГЛОБАЛЬНЫЙ ФОН (сетка и свечение) -->
		<div class="pointer-events-none absolute inset-0 z-0">
			<div
				class="absolute inset-0 bg-[radial-gradient(var(--color-muted-foreground)_1px,transparent_1px)] [mask-image:radial-gradient(ellipse_80%_80%_at_50%_50%,#000_40%,transparent_100%)] [background-size:32px_32px] opacity-[0.03] dark:opacity-[0.08]"
			></div>

			<div
				class="bg-primary/5 dark:bg-primary/15 absolute top-0 left-1/2 h-[400px] w-[800px] -translate-x-1/2 rounded-full blur-[120px]"
			></div>

			<div
				class="absolute -right-20 -bottom-40 h-[500px] w-[600px] rounded-full bg-blue-500/5 blur-[120px] dark:bg-blue-500/10"
			></div>
		</div>

		<!-- Шапка (только для авторизованных и только на мобильных) -->
		{#if showAppChrome}
			<header
				class="bg-card/80 sticky top-0 z-20 flex h-14 items-center justify-between border-b px-4 backdrop-blur-xl md:hidden"
			>
				<a
					href={resolve('/(protected)/dashboard')}
					class="text-primary flex items-center gap-2 text-lg font-semibold"
				>
					<Logo class="size-5" />
					Spendlog
				</a>
				<div class="flex items-center gap-1">
					<ThemeToggle />
					<Button
						variant="ghost"
						size="icon"
						aria-label="Меню"
						aria-expanded={menuOpen}
						aria-controls="mobile-menu"
						onclick={() => (menuOpen = !menuOpen)}
					>
						{#if menuOpen}<X class="size-5" />{:else}<Menu class="size-5" />{/if}
					</Button>
				</div>
			</header>
		{/if}

		<!-- Мобильное меню -->
		{#if showAppChrome && menuOpen}
			<div
				id="mobile-menu"
				class="bg-card/95 absolute inset-x-0 top-14 z-30 grid gap-2 border-b p-4 shadow-lg backdrop-blur-xl md:hidden"
			>
				{@render navLinks()}
				<Button variant="ghost" class="text-muted-foreground justify-start gap-3" onclick={logout}>
					<LogOut class="size-5" />
					Выйти
				</Button>
			</div>
		{/if}

		<!-- Контент страницы -->
		<!-- Если авторизован: ограничиваем ширину. Если гость: растягиваем на весь экран -->
		<main
			class={showAppChrome
				? 'relative z-10 mx-auto w-full max-w-5xl flex-1 p-4 md:p-8'
				: 'relative z-10 flex w-full flex-1 flex-col'}
		>
			{@render children()}
		</main>
	</div>
</div>

<Toaster richColors position="bottom-right" />
