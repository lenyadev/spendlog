<script lang="ts">
	import type { Schemas } from '#lib/api/client.js';
	import { money } from '#lib/shared/utils/format.js';

	interface Props {
		report: Schemas['CategoryReport'] | null;
	}

	let { report }: Props = $props();
	let hoveredIndex = $state<number | null>(null);

	const palette = [
		'#22c55e', // изумрудный
		'#38bdf8', // небесно-голубой
		'#f59e0b', // янтарный
		'#a78bfa', // фиолетовый
		'#64748b' // графитовый (Прочее)
	];

	const total = $derived(Number(report?.total ?? 0));

	const slices = $derived.by(() => {
		const raw = [...(report?.items ?? [])]
			.map((i) => ({ ...i, value: Number(i.total) }))
			.filter((i) => i.value > 0)
			.sort((a, b) => b.value - a.value);

		if (!raw.length || total <= 0) return [];

		const top = raw.slice(0, 4);
		const restSum = raw.slice(4).reduce((acc, i) => acc + i.value, 0);
		if (restSum > 0) {
			top.push({
				category_id: -1,
				category_name: 'Прочее',
				group: null,
				total: String(restSum),
				value: restSum
			});
		}

		const radius = 64;
		const circumference = 2 * Math.PI * radius;
		const gap = top.length > 1 ? 4 : 0;
		let accumulated = 0;

		return top.map((item, idx) => {
			const fraction = item.value / total;
			const pct = Math.round(fraction * 100);
			const dash = fraction * circumference;
			const offset = -(accumulated * circumference + gap / 2);
			accumulated += fraction;

			return {
				...item,
				pct,
				color: palette[idx % palette.length],
				dashArray: `${Math.max(2, dash - gap)} ${circumference}`,
				dashOffset: offset
			};
		});
	});

	const activeSlice = $derived(hoveredIndex !== null ? slices[hoveredIndex] : null);
</script>

<section class="apple-glass flex flex-col justify-between rounded-2xl p-7">
	<h2 class="text-2xl font-bold tracking-tight text-foreground">Расходы по категориям</h2>

	{#if slices.length > 0}
		<div class="mt-6 flex flex-1 flex-col items-center gap-6 sm:flex-row sm:gap-7">
			<!-- SVG пончик -->
			<div class="relative flex size-44 shrink-0 items-center justify-center">
				<svg viewBox="0 0 160 160" class="size-full -rotate-90">
					<circle
						cx="80"
						cy="80"
						r="64"
						fill="none"
						stroke="var(--secondary)"
						stroke-opacity="0.6"
						stroke-width="20"
					/>
					{#each slices as slice, idx (slice.category_id)}
						<circle
							cx="80"
							cy="80"
							r="64"
							fill="none"
							stroke={slice.color}
							stroke-width="20"
							stroke-dasharray={slice.dashArray}
							stroke-dashoffset={slice.dashOffset}
							stroke-linecap="butt"
							opacity={hoveredIndex === null || hoveredIndex === idx ? 1 : 0.3}
							role="button"
							tabindex="0"
							onmouseenter={() => (hoveredIndex = idx)}
							onmouseleave={() => (hoveredIndex = null)}
							class="cursor-pointer transition-opacity duration-200 focus:outline-none"
						/>
					{/each}
				</svg>

				<div
					class="pointer-events-none absolute inset-0 flex flex-col items-center justify-center px-8 text-center"
				>
					<span
						class="max-w-full truncate text-base leading-tight font-bold text-foreground tabular-nums"
					>
						{money(activeSlice ? activeSlice.value : total)}
					</span>
					<span class="mt-1 max-w-full truncate text-xs font-medium text-muted-foreground">
						{activeSlice ? activeSlice.category_name : 'всего'}
					</span>
				</div>
			</div>

			<!-- Легенда справа: полное название + сумма + мини-шкала -->
			<div class="flex w-full min-w-0 flex-1 flex-col gap-2">
				{#each slices as slice, idx (slice.category_id)}
					<div
						role="button"
						tabindex="0"
						onmouseenter={() => (hoveredIndex = idx)}
						onmouseleave={() => (hoveredIndex = null)}
						class={[
							'flex flex-col gap-1.5 rounded-xl px-3.5 py-2.5 transition-all',
							hoveredIndex === idx
								? 'bg-foreground/8'
								: hoveredIndex !== null
									? 'opacity-45'
									: 'hover:bg-foreground/5'
						]}
					>
						<div class="flex items-center justify-between gap-3">
							<div class="flex min-w-0 items-center gap-3">
								<span class="size-3.5 shrink-0 rounded-[4px]" style:background-color={slice.color}
								></span>
								<span class="truncate text-base font-semibold text-foreground">
									{slice.category_name}
								</span>
							</div>

							<span class="shrink-0 text-base font-bold text-foreground tabular-nums">
								{money(slice.value)}
							</span>
						</div>

						<div class="flex items-center gap-3 pl-6.5">
							<div class="h-1.5 flex-1 overflow-hidden rounded-full bg-secondary/70">
								<div
									class="h-full rounded-full transition-all duration-300"
									style:width="{slice.pct}%"
									style:background-color={slice.color}
								></div>
							</div>
							<span class="text-sm font-medium text-muted-foreground tabular-nums">
								{slice.pct}%
							</span>
						</div>
					</div>
				{/each}
			</div>
		</div>
	{:else}
		<div
			class="mt-6 flex min-h-52 flex-1 items-center justify-center rounded-xl border border-dashed border-border/70 bg-background/30 px-4 py-12 text-center text-[15px] text-muted-foreground"
		>
			Нет расходов за выбранный период
		</div>
	{/if}
</section>
