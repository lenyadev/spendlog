<script lang="ts">
	import { onMount } from 'svelte';
	import { toggleMode, mode } from 'mode-watcher';
	import { ArrowRight, ChartPie, Target, Wallet, Moon, Sun } from '@lucide/svelte';
	import { api, type Schemas } from '#lib/api/client.js';
	import { markLandingSeen } from '#lib/features/auth/session.js';
	import Logo from '#lib/shared/components/Logo.svelte';

	let registrationEnabled = $state(true);
	const isDark = $derived(mode.current === 'dark');
	const previewSrc = $derived(
		isDark ? '/screenshots/dashboard-dark.png' : '/screenshots/dashboard-light.png'
	);

	onMount(async () => {
		markLandingSeen();
		try {
			const status = await api<Schemas['RegistrationStatus']>('/auth/registration-status');
			registrationEnabled = status.enabled;
		} catch {
			// Сервер недоступен — оставляем кнопки по умолчанию
		}
	});

	const features = [
		{
			icon: Wallet,
			title: 'Операции и шаблоны',
			description: 'Быстрая запись расходов и доходов, теги и регулярные платежи.'
		},
		{
			icon: ChartPie,
			title: 'Бюджет 50 / 30 / 20',
			description: 'Контроль лимитов по категориям и расчёт доступной суммы на день.'
		},
		{
			icon: Target,
			title: 'Финансовые цели',
			description: 'Накопления с прогнозом даты достижения и рекомендованным взносом.'
		}
	];
</script>

<svelte:head>
	<title>Spendlog</title>
</svelte:head>

<div class="relative flex min-h-dvh flex-col overflow-hidden">
	<!-- Фоновые блики -->
	<div class="pointer-events-none fixed inset-0 -z-10 overflow-hidden bg-background">
		<div class="absolute -top-32 left-1/4 size-128 rounded-full bg-primary/14 blur-3xl"></div>
		<div class="absolute right-1/6 bottom-0 size-112 rounded-full bg-sky-400/12 blur-3xl"></div>
	</div>

	<!-- Шапка -->
	<header class="mx-auto flex w-full max-w-6xl items-center justify-between px-6 py-6">
		<a href="/">
			<Logo size="lg" />
		</a>

		<div class="flex items-center gap-3">
			<button
				type="button"
				aria-label="Переключить тему"
				onclick={toggleMode}
				class="apple-glass-btn flex size-10 items-center justify-center rounded-xl text-muted-foreground transition-colors hover:text-foreground"
			>
				{#if isDark}
					<Sun class="size-4.5" />
				{:else}
					<Moon class="size-4.5" />
				{/if}
			</button>

			<a
				href="/login"
				class="apple-glass-btn inline-flex h-10 items-center rounded-xl px-4 text-[15px] font-semibold transition-all"
			>
				Войти
			</a>

			{#if registrationEnabled}
				<a
					href="/register"
					class="apple-glass-primary inline-flex h-10 items-center gap-1.5 rounded-xl px-4.5 text-[15px] font-semibold transition-all"
				>
					<span>Начать</span>
					<ArrowRight class="size-4" />
				</a>
			{/if}
		</div>
	</header>

	<!-- Основной экран -->
	<main
		class="apple-page-enter mx-auto flex w-full max-w-6xl flex-1 flex-col justify-center gap-14 px-6 py-8"
	>
		<section class="grid grid-cols-1 items-center gap-10 lg:grid-cols-[0.9fr_1.1fr]">
			<div class="flex flex-col items-start gap-6">
				<h1 class="text-4xl leading-tight font-bold tracking-tight text-foreground sm:text-5xl">
					Контроль трат без сложных таблиц
				</h1>

				<p class="max-w-md text-lg leading-relaxed text-muted-foreground">
					Записывайте операции, следите за лимитами и копите на цели.
				</p>

				<div class="flex flex-wrap items-center gap-3.5 pt-1">
					{#if registrationEnabled}
						<a
							href="/register"
							class="apple-glass-primary inline-flex h-12 items-center gap-2 rounded-xl px-6 text-base font-semibold transition-all"
						>
							<span>Начать</span>
							<ArrowRight class="size-4.5" />
						</a>
					{/if}

					<a
						href="/login"
						class="apple-glass-btn inline-flex h-12 items-center rounded-xl px-6 text-base font-semibold transition-all"
					>
						Войти
					</a>
				</div>
			</div>

			<!-- Скриншот дашборда в стеклянной рамке -->
			<div class="apple-glass overflow-hidden rounded-2xl p-2 shadow-2xl">
				<img
					src={previewSrc}
					alt="Интерфейс Spendlog"
					class="block w-full rounded-xl object-cover"
				/>
			</div>
		</section>

		<!-- 3 карточки -->
		<section class="grid grid-cols-1 gap-5 md:grid-cols-3">
			{#each features as { icon: Icon, title, description } (title)}
				<div class="apple-glass apple-glass-interactive flex flex-col gap-3 rounded-2xl p-6">
					<div
						class="flex size-10 items-center justify-center rounded-xl bg-primary/15 text-success"
					>
						<Icon class="size-5" />
					</div>
					<h2 class="text-lg font-bold tracking-tight text-foreground">{title}</h2>
					<p class="text-[15px] leading-relaxed text-muted-foreground">{description}</p>
				</div>
			{/each}
		</section>
	</main>
</div>
