<script lang="ts">
	import Logo from '#components/Logo.svelte';
	import { Button } from '#lib/components/ui/button/index.js';
	import { Card } from '#lib/components/ui/card/index.js';
	import { resolve } from '$app/paths';
	import { Wallet, Gauge, PieChart } from '@lucide/svelte';

	const features = [
		{
			icon: Wallet,
			title: 'Доходы и расходы',
			text: 'Фиксируйте траты и поступления в пару кликов — журнал держит всё в порядке.'
		},
		{
			icon: Gauge,
			title: 'Лимит на месяц',
			text: 'Задайте лимит: при превышении сумма подсветится, и вы заметите это раньше, чем банк.'
		},
		{
			icon: PieChart,
			title: 'Отчёты по категориям',
			text: 'Смотрите, куда на самом деле уходят деньги, в разбивке по категориям.'
		}
	];
</script>

<svelte:head>
	<title>Spendlog — учёт личных финансов</title>
	<meta
		name="description"
		content="Спокойный учёт доходов и расходов, лимиты и отчёты по категориям."
	/>
</svelte:head>

<div class="flex w-full flex-1 flex-col items-center justify-center px-4 py-16 sm:py-24">
	<!-- HERO -->
	<section class="flex w-full max-w-3xl flex-col items-center text-center">
		<div class="rise flex items-center justify-center gap-3">
			<div
				class="border-primary/20 bg-primary/10 flex h-12 w-12 items-center justify-center rounded-xl border shadow-[inset_0_1px_0_rgba(255,255,255,0.1)] backdrop-blur-sm"
			>
				<Logo class="text-primary h-7 w-7" />
			</div>
			<span class="text-foreground text-2xl font-bold tracking-tight"> Spendlog </span>
		</div>

		<h1
			class="rise text-foreground mt-8 w-full text-3xl leading-tight font-semibold tracking-tight text-balance [animation-delay:80ms] sm:text-5xl"
		>
			Отдохните от бюджета.
			<span class="mt-3 block">
				<span class="text-primary">Spendlog</span> возьмёт его на себя.
			</span>
		</h1>

		<p
			class="rise text-muted-foreground mt-6 w-full max-w-xl text-base text-balance [animation-delay:160ms] sm:text-lg"
		>
			Один журнал для доходов и расходов: лимиты, категории и отчёты — без таблиц и ручных
			подсчётов.
		</p>

		<!-- КНОПКИ -->
		<div class="rise mt-10 flex flex-wrap justify-center gap-4 [animation-delay:240ms]">
			<Button
				href={resolve('/(guest)/register')}
				class="group border-primary/50 relative h-12 overflow-hidden border px-8 text-base shadow-[0_0_20px_-5px_var(--primary)] transition-all duration-300 hover:-translate-y-1 hover:shadow-[0_0_30px_-2px_var(--primary)]"
			>
				<div
					class="absolute inset-0 bg-gradient-to-b from-white/20 to-transparent opacity-0 transition-opacity duration-300 group-hover:opacity-100"
				></div>
				<span class="relative">Начать</span>
			</Button>

			<Button
				href={resolve('/(guest)/login')}
				variant="outline"
				class="border-border/50 bg-background/60 hover:border-primary/50 hover:bg-primary/5 h-12 px-8 text-base backdrop-blur-md transition-all duration-300 hover:-translate-y-1"
			>
				Войти
			</Button>
		</div>
	</section>

	<!-- СЕТКА КАРТОЧЕК -->
	<section class="mt-24 grid w-full max-w-5xl gap-6 sm:grid-cols-3">
		{#each features as { icon: Icon, title, text }, i (title)}
			<Card
				class="rise group border-border/40 bg-card/40 hover:border-primary/30 hover:bg-card/60 hover:shadow-primary/5 flex h-full flex-col items-center p-8 text-center backdrop-blur-md transition-all duration-300 hover:-translate-y-1 hover:shadow-2xl"
				style="animation-delay: {320 + i * 80}ms"
			>
				<div
					class="border-primary/10 bg-primary/10 text-primary group-hover:bg-primary/20 group-hover:text-primary mb-6 flex h-14 w-14 items-center justify-center rounded-2xl border shadow-[inset_0_1px_0_rgba(255,255,255,0.1)] transition-colors duration-300"
				>
					<Icon class="h-7 w-7" />
				</div>

				<h2 class="text-card-foreground text-xl font-semibold">{title}</h2>
				<p class="text-muted-foreground mt-3 text-base leading-relaxed">
					{text}
				</p>
			</Card>
		{/each}
	</section>

	<!-- ФУТЕР -->
	<footer class="rise text-muted-foreground mt-24 text-center text-sm [animation-delay:560ms]">
		Учебный проект: FastAPI, PostgreSQL, Svelte 5
		<span class="mx-1">·</span>
		<a
			href="https://github.com/lenyadev/spendlog"
			target="_blank"
			rel="noopener noreferrer"
			class="hover:text-primary underline underline-offset-2 transition-colors"
		>
			Репозиторий на Github
		</a>
	</footer>
</div>
