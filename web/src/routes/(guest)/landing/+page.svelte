<script lang="ts">
	import { Button } from '#lib/components/ui/button/index.js';
	import { Card } from '#lib/components/ui/card/index.js';
	import { resolve } from '$app/paths';
	import { Wallet, Gauge, ChartPie } from '@lucide/svelte';

	const features = [
		{
			icon: Wallet,
			title: 'Доходы и расходы',
			text: 'Записывайте траты и поступления за несколько секунд. Журнал держит всё в порядке.'
		},
		{
			icon: Gauge,
			title: 'Лимит на месяц',
			text: 'Задайте лимит и следите за остатком: когда он близко, полоса меняет цвет.'
		},
		{
			icon: ChartPie,
			title: 'Отчёты по категориям',
			text: 'Смотрите, куда на самом деле уходят деньги, в процентах и суммах.'
		}
	];

	const steps = [
		{
			title: 'Заведите категории',
			text: 'Создайте свои: «Еда», «Транспорт», «Жильё». Название на ваш вкус.'
		},
		{
			title: 'Записывайте операции',
			text: 'Доход или расход, сумма, категория и дата. Остальное приложение посчитает.'
		},
		{
			title: 'Следите за месяцем',
			text: 'Остаток, процент лимита и отчёт подскажут, укладываетесь ли вы.'
		}
	];
</script>

<svelte:head>
	<title>Spendlog — учёт личных финансов</title>
	<meta
		name="description"
		content="Спокойный учёт доходов и расходов, лимит на месяц и отчёты по категориям."
	/>
</svelte:head>

<div class="relative isolate flex w-full flex-1 flex-col items-center px-4 py-16 sm:py-24">
	<!-- мягкое свечение за заголовком -->
	<div
		aria-hidden="true"
		class="pointer-events-none absolute inset-x-0 top-0 -z-10 h-[460px]"
		style="background: radial-gradient(60% 60% at 50% 0%, color-mix(in oklab, var(--primary) 18%, transparent), transparent)"
	></div>

	<!-- HERO -->
	<section class="flex w-full max-w-3xl flex-col items-center text-center">
		<h1
			class="rise text-foreground text-4xl leading-tight font-semibold tracking-tight text-balance sm:text-6xl"
		>
			Вы тратите.
			<span class="text-primary block">Spendlog считает.</span>
		</h1>

		<p class="rise text-muted-foreground mt-6 max-w-xl text-lg text-balance [animation-delay:80ms]">
			Доходы, расходы и лимит на месяц в одном месте. Без таблиц и ручных подсчётов.
		</p>

		<div class="rise mt-10 flex flex-wrap justify-center gap-3 [animation-delay:160ms]">
			<Button href={resolve('/(guest)/register')} size="lg" class="px-8">Начать</Button>
			<Button
				href={resolve('/(guest)/login')}
				variant="outline"
				size="lg"
				class="border-foreground/20 px-8"
			>
				Войти
			</Button>
		</div>
	</section>

	<!-- СКРИНШОТ -->
	<section
		class="rise mt-16 w-full max-w-5xl [animation-delay:240ms]"
		aria-label="Скриншот приложения"
	>
		<div
			class="overflow-hidden rounded-xl border shadow-2xl"
			style="mask-image: linear-gradient(to bottom, black 75%, transparent)"
		>
			<img
				src="/screenshots/dashboard-light.jpg"
				width="1600"
				height="900"
				alt="Обзор месяца в Spendlog: доходы, расходы, баланс и лимит"
				class="block w-full dark:hidden"
			/>
			<img
				src="/screenshots/dashboard-dark.jpg"
				width="1600"
				height="900"
				alt="Обзор месяца в Spendlog в тёмной теме"
				class="hidden w-full dark:block"
			/>
		</div>
	</section>

	<!-- ВОЗМОЖНОСТИ -->
	<section class="mt-24 grid w-full max-w-5xl gap-6 sm:grid-cols-3">
		<h2 class="sr-only">Возможности</h2>
		{#each features as { icon: Icon, title, text }, i (title)}
			<Card
				class="rise flex h-full flex-col items-center p-8 text-center shadow-sm"
				style="animation-delay: {320 + i * 80}ms"
			>
				<div
					class="bg-primary/10 text-primary mb-5 flex size-14 items-center justify-center rounded-2xl"
				>
					<Icon class="size-7" aria-hidden="true" />
				</div>
				<h3 class="text-card-foreground text-xl font-semibold">{title}</h3>
				<p class="text-muted-foreground mt-3 leading-relaxed">{text}</p>
			</Card>
		{/each}
	</section>

	<!-- КАК ЭТО РАБОТАЕТ -->
	<section class="mt-24 w-full max-w-5xl">
		<h2 class="text-center text-2xl font-semibold tracking-tight sm:text-3xl">Как это работает</h2>
		<ol class="mt-10 grid gap-8 sm:grid-cols-3">
			{#each steps as step, i (step.title)}
				<li class="flex flex-col items-center text-center">
					<span
						class="bg-primary text-primary-foreground flex size-10 items-center justify-center rounded-full font-semibold"
					>
						{i + 1}
					</span>
					<h3 class="mt-4 text-lg font-semibold">{step.title}</h3>
					<p class="text-muted-foreground mt-2">{step.text}</p>
				</li>
			{/each}
		</ol>
	</section>

	<!-- ФУТЕР -->
	<footer class="text-muted-foreground mt-24 text-center text-sm">
		Учебный проект: FastAPI, PostgreSQL, SvelteKit
		<span class="mx-1">·</span>
		<a
			href="https://github.com/lenyadev/spendlog"
			target="_blank"
			rel="noopener noreferrer"
			class="hover:text-primary underline underline-offset-2 transition-colors"
		>
			Репозиторий на GitHub
		</a>
	</footer>
</div>
