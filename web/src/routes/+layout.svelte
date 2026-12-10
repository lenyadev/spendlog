<script lang="ts">
	import '#lib/stores/theme.js';
	import '../app.css';
	import { ArrowLeftRight, LayoutGrid, LogOut, Gauge, ChartColumn, House } from '@lucide/svelte';
	import { Button } from '#lib/components/ui/button/index.js';
	import { Toaster } from '#lib/components/ui/sonner/index.js';
	import { accessToken } from '#lib/stores/auth.js';
	import { logout } from '#lib/api/auth.js';
	import Logo from '#components/Logo.svelte';
	import ThemeToggle from '#components/ThemeToggle.svelte';
	import BottomNav from '#components/BottomNav.svelte';
	import { page } from '$app/state';
	import { resolve } from '$app/paths';

	let { children } = $props();

	const nav = [
		{ href: resolve('/(protected)/dashboard'), label: 'Главная', icon: House },
		{ href: resolve('/(protected)/transactions'), label: 'Операции', icon: ArrowLeftRight },
		{ href: resolve('/(protected)/categories'), label: 'Категории', icon: LayoutGrid },
		{ href: resolve('/(protected)/limit'), label: 'Лимит', icon: Gauge },
		{ href: resolve('/(protected)/analytics'), label: 'Аналитика', icon: ChartColumn }
	];

	const isActive = (href: string) =>
		href === '/' ? page.url.pathname === '/' : page.url.pathname.startsWith(href);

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

<div class="bg-background flex min-h-dvh flex-col md:flex-row">
	{#if showAppChrome}
		<!-- Сайдбар (десктоп) -->
		<aside
			aria-label="Боковое меню"
			class="border-border/50 bg-card/55 dark:border-border/40 dark:bg-card/40 z-20 hidden overflow-y-auto border-r p-4 shadow-[inset_-1px_0_0_0_rgba(255,255,255,0.6),4px_0_24px_-12px_rgba(0,0,0,0.08)] backdrop-blur-xl backdrop-saturate-150 md:fixed md:inset-y-0 md:left-0 md:flex md:w-60 md:flex-col dark:shadow-[inset_-1px_0_0_0_rgba(255,255,255,0.06)]"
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
		<!-- ГЛОБАЛЬНЫЙ ФОН (fixed, чтобы свечение всегда было за карточками при скролле) -->
		<div
			class="pointer-events-none fixed inset-0 z-0 overflow-hidden {showAppChrome
				? 'md:left-60'
				: ''}"
		>
			<div
				class="absolute inset-0 bg-[radial-gradient(var(--color-muted-foreground)_1px,transparent_1px)] [mask-image:radial-gradient(ellipse_80%_80%_at_50%_50%,#000_40%,transparent_100%)] [background-size:32px_32px] opacity-[0.04] dark:opacity-[0.08]"
			></div>

			<div
				class="bg-primary/15 dark:bg-primary/25 absolute -top-10 left-1/2 h-[260px] w-[360px] -translate-x-1/2 rounded-full blur-[80px] md:top-0 md:h-[400px] md:w-[800px] md:blur-[120px]"
			></div>

			<div
				class="absolute -right-10 bottom-10 h-[280px] w-[320px] rounded-full bg-blue-500/12 blur-[80px] md:-right-20 md:-bottom-40 md:h-[500px] md:w-[600px] md:blur-[120px] dark:bg-blue-500/18"
			></div>
		</div>

		<!-- Шапка (мобильная: логотип + тема + выход) -->
		{#if showAppChrome}
			<header
				class="bg-card/80 sticky top-0 z-20 border-b pt-[env(safe-area-inset-top)] backdrop-blur-xl md:hidden"
			>
				<div class="flex h-14 items-center justify-between px-4">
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
							aria-label="Выйти"
							class="text-muted-foreground"
							onclick={logout}
						>
							<LogOut class="size-5" />
						</Button>
					</div>
				</div>
			</header>
		{/if}

		<!-- Контент страницы (pb-20 на мобильных, чтобы BottomNav не закрывал контент) -->
		<main
			class={showAppChrome
				? 'relative z-10 mx-auto w-full max-w-5xl flex-1 p-4 pb-[calc(5rem+env(safe-area-inset-bottom))] md:p-8'
				: 'relative z-10 flex w-full flex-1 flex-col'}
		>
			{@render children()}
		</main>
	</div>
</div>

{#if showAppChrome}
	<BottomNav items={nav} />
{/if}

<Toaster
	richColors
	position="bottom-right"
	class="!bottom-[calc(4rem+env(safe-area-inset-bottom))] md:!bottom-4"
/>
