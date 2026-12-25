<script lang="ts">
	import '#lib/stores/theme.js';
	import '../app.css';
	import {
		ArrowLeftRight,
		ChartColumn,
		ChevronsLeft,
		ChevronsRight,
		Gauge,
		House,
		Keyboard,
		LayoutGrid,
		LogOut,
		Settings,
		Tags
	} from '@lucide/svelte';
	import { toast } from 'svelte-sonner';

	import { Button } from '#lib/components/ui/button/index.js';
	import { Toaster } from '#lib/components/ui/sonner/index.js';
	import { accessToken } from '#lib/stores/auth.js';
	import { logout } from '#lib/api/auth.js';
	import { listCategories, type Category } from '#lib/api/categories.js';
	import { createTransaction, type TransactionInput } from '#lib/api/transactions.js';
	import { SidebarState } from '#lib/state/sidebar.svelte.js';
	import Logo from '#components/Logo.svelte';
	import ThemeToggle from '#components/ThemeToggle.svelte';
	import BottomNav from '#components/BottomNav.svelte';
	import ShortcutsDialog from '#components/ShortcutsDialog.svelte';
	import TransactionFormDialog from '#components/TransactionFormDialog.svelte';
	import { goto, invalidateAll } from '$app/navigation';
	import { page } from '$app/state';
	import { resolve } from '$app/paths';

	let { children } = $props();

	const sidebar = new SidebarState();

	let quickCreateOpen = $state(false);
	let shortcutsOpen = $state(false);
	let quickCategories = $state<Category[]>([]);
	let pendingGoPrefix = false;
	let goTimer: ReturnType<typeof setTimeout> | null = null;

	const nav = [
		{ href: resolve('/(protected)/dashboard'), label: 'Главная', icon: House },
		{ href: resolve('/(protected)/transactions'), label: 'Операции', icon: ArrowLeftRight },
		{ href: resolve('/(protected)/categories'), label: 'Категории', icon: LayoutGrid },
		{ href: resolve('/(protected)/tags'), label: 'Теги', icon: Tags },
		{ href: resolve('/(protected)/limit'), label: 'Лимит', icon: Gauge },
		{ href: resolve('/(protected)/analytics'), label: 'Аналитика', icon: ChartColumn }
	];

	const secondaryNav = [
		{ href: resolve('/(protected)/settings'), label: 'Настройки', icon: Settings }
	];

	const goRoutes: Record<string, string> = {
		d: resolve('/(protected)/dashboard'),
		t: resolve('/(protected)/transactions'),
		c: resolve('/(protected)/categories'),
		l: resolve('/(protected)/limit'),
		a: resolve('/(protected)/analytics'),
		s: resolve('/(protected)/settings')
	};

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

	function isEditableTarget(target: EventTarget | null): boolean {
		const el = target as HTMLElement | null;
		if (!el) return false;
		const tag = el.tagName;
		return tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || el.isContentEditable;
	}

	function clearGoPrefix() {
		pendingGoPrefix = false;
		if (goTimer) {
			clearTimeout(goTimer);
			goTimer = null;
		}
	}

	async function openQuickCreate() {
		if (quickCategories.length === 0) {
			quickCategories = await listCategories().catch(() => []);
		}
		quickCreateOpen = true;
	}

	async function handleQuickSave(input: TransactionInput) {
		await createTransaction(input);
		toast.success('Операция добавлена');
		await invalidateAll();
	}

	function handleWindowKeydown(event: KeyboardEvent) {
		if (!showAppChrome) return;
		if (isEditableTarget(event.target)) return;

		const key = event.key.toLowerCase();

		if ((event.metaKey || event.ctrlKey) && key === 'b') {
			event.preventDefault();
			sidebar.toggle();
			return;
		}

		if (event.metaKey || event.ctrlKey || event.altKey) return;

		if (event.key === 'Escape') {
			clearGoPrefix();
			if (shortcutsOpen) shortcutsOpen = false;
			return;
		}

		if (quickCreateOpen || shortcutsOpen || document.querySelector('[role="dialog"]')) {
			return;
		}

		if (pendingGoPrefix) {
			clearGoPrefix();
			const targetHref = goRoutes[key];
			if (targetHref) {
				event.preventDefault();
				void goto(targetHref);
			}
			return;
		}

		if (key === 'g') {
			pendingGoPrefix = true;
			goTimer = setTimeout(clearGoPrefix, 800);
			return;
		}

		if (key === 'n') {
			event.preventDefault();
			void openQuickCreate();
			return;
		}

		if (event.key === '?') {
			event.preventDefault();
			shortcutsOpen = !shortcutsOpen;
		}
	}
</script>

<svelte:window onkeydown={handleWindowKeydown} />
{#snippet navLinks()}
	<nav class="grid gap-1" aria-label="Основное меню">
		{#each nav as item (item.href)}
			<a
				href={item.href}
				aria-current={isActive(item.href) ? 'page' : undefined}
				aria-label={sidebar.collapsed ? item.label : undefined}
				title={sidebar.collapsed ? item.label : undefined}
				class="flex items-center rounded-lg py-2 text-sm font-medium transition-colors {sidebar.collapsed
					? 'justify-center px-0'
					: 'gap-3 px-3'} {isActive(item.href)
					? 'bg-primary/10 text-primary'
					: 'text-muted-foreground hover:bg-muted hover:text-foreground'}"
			>
				<item.icon class="size-5 shrink-0" />
				{#if !sidebar.collapsed}
					<span class="truncate">{item.label}</span>
				{/if}
			</a>
		{/each}
	</nav>
{/snippet}

{#snippet navSecondaryLinks()}
	<nav class="grid gap-1" aria-label="Дополнительное меню">
		{#each secondaryNav as item (item.href)}
			<a
				href={item.href}
				aria-current={isActive(item.href) ? 'page' : undefined}
				aria-label={sidebar.collapsed ? item.label : undefined}
				title={sidebar.collapsed ? item.label : undefined}
				class="flex items-center rounded-lg py-2 text-sm font-medium transition-colors {sidebar.collapsed
					? 'justify-center px-0'
					: 'gap-3 px-3'} {isActive(item.href)
					? 'bg-primary/10 text-primary'
					: 'text-muted-foreground hover:bg-muted hover:text-foreground'}"
			>
				<item.icon class="size-5 shrink-0" />
				{#if !sidebar.collapsed}
					<span class="truncate">{item.label}</span>
				{/if}
			</a>
		{/each}
	</nav>
{/snippet}

<div class="flex min-h-dvh flex-col md:flex-row">
	{#if showAppChrome}
		<aside
			aria-label="Боковое меню"
			class="z-20 hidden overflow-x-hidden overflow-y-auto border-r border-border/50 bg-card/55 shadow-[inset_-1px_0_0_0_rgba(255,255,255,0.6),4px_0_24px_-12px_rgba(0,0,0,0.08)] backdrop-blur-xl backdrop-saturate-150 transition-[width,padding] duration-200 ease-out md:fixed md:inset-y-0 md:left-0 md:flex md:flex-col dark:border-border/40 dark:bg-card/40 dark:shadow-[inset_-1px_0_0_0_rgba(255,255,255,0.06)] {sidebar.collapsed
				? 'md:w-[68px] md:px-2.5 md:py-4'
				: 'md:w-60 md:p-4'}"
		>
			<div
				class="mb-6 flex items-center {sidebar.collapsed
					? 'justify-center'
					: 'justify-between gap-2 pl-3'}"
			>
				<a
					href={resolve('/(protected)/dashboard')}
					aria-label="Spendlog — на главную"
					title={sidebar.collapsed ? 'Spendlog' : undefined}
					class="flex min-w-0 items-center gap-2 text-xl font-semibold text-primary"
				>
					<Logo class="size-6 shrink-0" />
					{#if !sidebar.collapsed}
						<span class="truncate">Spendlog</span>
					{/if}
				</a>

				{#if !sidebar.collapsed}
					<Button
						variant="ghost"
						size="icon"
						aria-label="Свернуть боковое меню"
						title="Свернуть меню (⌘B)"
						class="size-8 shrink-0 text-muted-foreground hover:text-foreground"
						onclick={sidebar.toggle}
					>
						<ChevronsLeft class="size-4" />
					</Button>
				{/if}
			</div>

			{@render navLinks()}

			<div class="mt-auto grid gap-1 {sidebar.collapsed ? 'justify-items-center' : ''}">
				<div class="w-full border-t border-border/50 pt-3 {sidebar.collapsed ? 'mt-1' : 'mb-1'}">
					{@render navSecondaryLinks()}
				</div>

				{#if sidebar.collapsed}
					<Button
						variant="ghost"
						size="icon"
						aria-label="Развернуть боковое меню"
						title="Развернуть меню (⌘B)"
						class="size-9 text-muted-foreground hover:text-foreground"
						onclick={sidebar.toggle}
					>
						<ChevronsRight class="size-5" />
					</Button>
					<Button
						variant="ghost"
						size="icon"
						aria-label="Горячие клавиши"
						title="Горячие клавиши (?)"
						class="size-9 text-muted-foreground hover:text-foreground"
						onclick={() => (shortcutsOpen = true)}
					>
						<Keyboard class="size-5" />
					</Button>
				{:else}
					<Button
						variant="ghost"
						class="justify-between text-muted-foreground"
						onclick={() => (shortcutsOpen = true)}
					>
						<span class="flex items-center gap-3 truncate">
							<Keyboard class="size-5 shrink-0" />
							<span class="truncate">Клавиши</span>
						</span>
						<kbd
							class="rounded border border-border bg-muted px-1.5 py-0.5 font-mono text-[11px] text-muted-foreground"
						>
							?
						</kbd>
					</Button>
				{/if}

				<ThemeToggle labeled={!sidebar.collapsed} />

				{#if sidebar.collapsed}
					<Button
						variant="ghost"
						size="icon"
						aria-label="Выйти"
						title="Выйти"
						class="size-9 text-muted-foreground hover:text-foreground"
						onclick={logout}
					>
						<LogOut class="size-5" />
					</Button>
				{:else}
					<Button
						variant="ghost"
						class="justify-start gap-3 text-muted-foreground"
						onclick={logout}
					>
						<LogOut class="size-5 shrink-0" />
						<span class="truncate">Выйти</span>
					</Button>
				{/if}
			</div>
		</aside>
	{/if}
	<div
		class="relative flex min-w-0 flex-1 flex-col transition-[padding] duration-200 ease-out {showAppChrome
			? sidebar.collapsed
				? 'md:pl-[68px]'
				: 'md:pl-60'
			: ''}"
	>
		<div
			class="pointer-events-none fixed inset-0 z-0 overflow-hidden transition-[left] duration-200 ease-out {showAppChrome
				? sidebar.collapsed
					? 'md:left-[68px]'
					: 'md:left-60'
				: ''}"
		>
			<div
				class="absolute inset-0 bg-[radial-gradient(var(--color-muted-foreground)_1px,transparent_1px)] [mask-image:radial-gradient(ellipse_80%_80%_at_50%_50%,#000_40%,transparent_100%)] [background-size:32px_32px] opacity-[0.04] dark:opacity-[0.08]"
			></div>
			<div
				class="pointer-events-none absolute inset-x-0 top-0 h-[340px] bg-[linear-gradient(to_bottom,rgba(16,185,129,0.12)_0%,rgba(16,185,129,0.04)_45%,transparent_100%)] md:left-1/2 md:h-[720px] md:w-[1400px] md:-translate-x-1/2 md:bg-[radial-gradient(closest-side,rgba(16,185,129,0.13)_0%,rgba(16,185,129,0.05)_45%,transparent_100%)] dark:bg-[linear-gradient(to_bottom,rgba(16,185,129,0.20)_0%,rgba(16,185,129,0.07)_45%,transparent_100%)] dark:md:bg-[radial-gradient(closest-side,rgba(16,185,129,0.20)_0%,rgba(16,185,129,0.08)_45%,transparent_100%)]"
			></div>
			<div
				class="pointer-events-none absolute inset-x-0 bottom-0 h-[260px] bg-[linear-gradient(to_top,rgba(59,130,246,0.07)_0%,rgba(59,130,246,0.02)_50%,transparent_100%)] md:inset-x-auto md:-right-48 md:-bottom-48 md:h-[780px] md:w-[1100px] md:bg-[radial-gradient(closest-side,rgba(59,130,246,0.09)_0%,rgba(59,130,246,0.03)_45%,transparent_100%)] dark:bg-[linear-gradient(to_top,rgba(59,130,246,0.12)_0%,rgba(59,130,246,0.04)_50%,transparent_100%)] dark:md:bg-[radial-gradient(closest-side,rgba(59,130,246,0.15)_0%,rgba(59,130,246,0.05)_45%,transparent_100%)]"
			></div>
		</div>

		{#if showAppChrome}
			<header
				class="sticky top-0 z-20 border-b bg-card/80 pt-[env(safe-area-inset-top)] backdrop-blur-xl md:hidden"
			>
				<div class="flex h-14 items-center justify-between px-4">
					<a
						href={resolve('/(protected)/dashboard')}
						class="flex items-center gap-2 text-lg font-semibold text-primary"
					>
						<Logo class="size-5" />
						Spendlog
					</a>
					<div class="flex items-center gap-1">
						<a
							href={resolve('/(protected)/settings')}
							aria-label="Настройки"
							class="rounded-lg p-2 text-muted-foreground transition-colors hover:bg-muted hover:text-foreground"
						>
							<Settings class="size-5" />
						</a>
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

		<main
			class={showAppChrome
				? 'relative z-10 mx-auto w-full max-w-5xl flex-1 p-4 pb-[calc(5rem+env(safe-area-inset-bottom))] md:p-8'
				: 'relative z-30 flex w-full flex-1 flex-col'}
		>
			{@render children()}
		</main>
	</div>
</div>

{#if showAppChrome}
	<BottomNav items={nav} />
	<ShortcutsDialog bind:open={shortcutsOpen} />
	<TransactionFormDialog
		bind:open={quickCreateOpen}
		categories={quickCategories}
		onsave={handleQuickSave}
	/>
{/if}

<Toaster
	richColors
	position="bottom-right"
	class="!bottom-[calc(4rem+env(safe-area-inset-bottom))] md:!bottom-4"
/>
