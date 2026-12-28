<script lang="ts">
	import type { DailyPoint } from '../analytics.svelte.js';
	import { money } from '#lib/shared/utils/format.js';

	interface Props {
		series: DailyPoint[];
	}

	let { series }: Props = $props();
	let mode = $state<'cumulative' | 'daily'>('cumulative');
	let hoverIdx = $state<number | null>(null);

	const width = 560;
	const height = 210;
	const padX = 12;
	const padY = 16;

	const values = $derived(series.map((p) => (mode === 'cumulative' ? p.cumulative : p.amount)));
	const maxVal = $derived(Math.max(1, ...values));

	const coords = $derived.by(() => {
		if (series.length === 0) return [];
		const stepX = series.length > 1 ? (width - padX * 2) / (series.length - 1) : 0;
		return series.map((pt, i) => {
			const val = mode === 'cumulative' ? pt.cumulative : pt.amount;
			const x = padX + i * stepX;
			const y = height - padY - (val / maxVal) * (height - padY * 2);
			return { ...pt, val, x, y };
		});
	});

	const linePath = $derived(
		coords.map((c, i) => `${i === 0 ? 'M' : 'L'} ${c.x.toFixed(1)} ${c.y.toFixed(1)}`).join(' ')
	);

	const areaPath = $derived.by(() => {
		if (!coords.length) return '';
		const first = coords[0];
		const last = coords[coords.length - 1];
		return `${linePath} L ${last.x.toFixed(1)} ${height - padY} L ${first.x.toFixed(1)} ${height - padY} Z`;
	});

	const activePoint = $derived(hoverIdx !== null ? coords[hoverIdx] : null);
</script>

<section class="apple-glass flex flex-col justify-between rounded-2xl p-7">
	<div class="flex items-start justify-between gap-4">
		<div class="min-w-0 flex-1">
			<h2 class="text-2xl font-bold tracking-tight text-foreground">Динамика расходов</h2>
			<p class="mt-1 truncate text-[15px] text-muted-foreground tabular-nums">
				{#if activePoint}
					{activePoint.label}:
					<strong class="font-semibold text-foreground">{money(activePoint.val)}</strong>
				{:else if coords.length}
					Накоплено за период:
					<strong class="font-semibold text-foreground">
						{money(coords[coords.length - 1].cumulative)}
					</strong>
				{:else}
					Нет данных за период
				{/if}
			</p>
		</div>

		<div
			class="flex shrink-0 rounded-xl border border-foreground/8 bg-background/40 p-1 text-sm font-semibold"
		>
			<button
				type="button"
				onclick={() => (mode = 'cumulative')}
				class={[
					'rounded-lg px-3 py-1.5 transition-all',
					mode === 'cumulative'
						? 'bg-accent/85 text-accent-foreground shadow-xs'
						: 'text-muted-foreground hover:text-foreground'
				]}
			>
				Накопительно
			</button>
			<button
				type="button"
				onclick={() => (mode = 'daily')}
				class={[
					'rounded-lg px-3 py-1.5 transition-all',
					mode === 'daily'
						? 'bg-accent/85 text-accent-foreground shadow-xs'
						: 'text-muted-foreground hover:text-foreground'
				]}
			>
				По дням
			</button>
		</div>
	</div>

	{#if coords.length > 0 && maxVal > 1}
		<div class="mt-5">
			<svg viewBox="0 0 {width} {height}" class="h-56 w-full overflow-visible">
				<defs>
					<linearGradient id="spend-area-grad" x1="0" y1="0" x2="0" y2="1">
						<stop offset="0%" stop-color="var(--primary)" stop-opacity="0.28" />
						<stop offset="100%" stop-color="var(--primary)" stop-opacity="0" />
					</linearGradient>
				</defs>

				<line
					x1={padX}
					y1={padY}
					x2={width - padX}
					y2={padY}
					stroke="var(--border)"
					stroke-opacity="0.55"
					stroke-dasharray="4 4"
				/>
				<line
					x1={padX}
					y1={height / 2}
					x2={width - padX}
					y2={height / 2}
					stroke="var(--border)"
					stroke-opacity="0.55"
					stroke-dasharray="4 4"
				/>
				<line
					x1={padX}
					y1={height - padY}
					x2={width - padX}
					y2={height - padY}
					stroke="var(--border)"
					stroke-opacity="0.7"
				/>

				<path d={areaPath} fill="url(#spend-area-grad)" />
				<path
					d={linePath}
					fill="none"
					stroke="var(--primary)"
					stroke-width="2.5"
					stroke-linecap="round"
					stroke-linejoin="round"
				/>

				{#if activePoint}
					<line
						x1={activePoint.x}
						y1={padY}
						x2={activePoint.x}
						y2={height - padY}
						stroke="var(--muted-foreground)"
						stroke-opacity="0.65"
						stroke-dasharray="3 3"
					/>
					<circle
						cx={activePoint.x}
						cy={activePoint.y}
						r="5.5"
						fill="var(--primary)"
						stroke="var(--card)"
						stroke-width="2"
					/>
				{/if}

				{#each coords as pt, idx (pt.day)}
					{@const colW = (width - padX * 2) / coords.length}
					<rect
						x={pt.x - colW / 2}
						y={0}
						width={colW}
						{height}
						fill="transparent"
						role="presentation"
						onmouseenter={() => (hoverIdx = idx)}
						onmouseleave={() => (hoverIdx = null)}
					/>
				{/each}
			</svg>

			<div
				class="mt-2 flex justify-between px-3 text-sm font-medium text-muted-foreground tabular-nums"
			>
				<span>{coords[0].label}</span>
				<span>{coords[Math.floor(coords.length / 2)].label}</span>
				<span>{coords[coords.length - 1].label}</span>
			</div>
		</div>
	{:else}
		<div
			class="mt-6 flex min-h-52 flex-1 items-center justify-center rounded-xl border border-dashed border-border/70 bg-background/30 px-4 py-12 text-center text-[15px] text-muted-foreground"
		>
			Недостаточно операций для построения графика
		</div>
	{/if}
</section>
