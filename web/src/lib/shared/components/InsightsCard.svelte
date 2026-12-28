<script lang="ts">
	import {
		TrendingUp,
		CheckCircle,
		AlertTriangle,
		CalendarClock,
		Sparkles,
		ChevronDown
	} from '@lucide/svelte';

	export type InsightEntry = {
		tone: 'success' | 'warning' | 'info';
		icon?: 'check' | 'warning' | 'pace' | 'trend' | 'sparkles';
		label: string;
		metric?: string;
		caption?: string;
	};

	interface Props {
		title?: string;
		items: InsightEntry[];
		emptyText?: string;
		defaultOpen?: boolean;
		layout?: 'stack' | 'grid';
	}

	let {
		title = 'Инсайты',
		items,
		emptyText = 'Добавьте операции или лимиты, чтобы увидеть подсказки по расходам.',
		defaultOpen = true,
		layout = 'stack'
	}: Props = $props();

	// svelte-ignore state_referenced_locally
	let open = $state(defaultOpen);
</script>

<section class="apple-glass rounded-2xl p-6">
	<button
		type="button"
		aria-expanded={open}
		onclick={() => (open = !open)}
		class="flex w-full items-center justify-between gap-3 text-left transition-opacity hover:opacity-85 focus:outline-none"
	>
		<div class="flex items-center gap-2.5">
			<Sparkles class="size-5 text-success" />
			<h2 class="text-2xl font-bold tracking-tight text-foreground">{title}</h2>
			{#if !open && items.length > 0}
				<span
					class="rounded-full bg-secondary/80 px-2.5 py-0.5 text-xs font-semibold text-muted-foreground tabular-nums"
				>
					{items.length}
				</span>
			{/if}
		</div>

		<span
			class="flex size-8 items-center justify-center rounded-lg text-muted-foreground transition-colors hover:bg-foreground/8 hover:text-foreground"
		>
			<ChevronDown class={['size-4.5 transition-transform duration-200', open && 'rotate-180']} />
		</span>
	</button>

	<div
		class={[
			'grid transition-[grid-template-rows,opacity] duration-200 ease-out',
			open ? 'grid-rows-[1fr] opacity-100' : 'grid-rows-[0fr] opacity-0'
		]}
	>
		<div class="overflow-hidden">
			{#if items.length > 0}
				<div
					class={[
						'mt-5',
						layout === 'grid'
							? items.length <= 2
								? 'grid grid-cols-2 gap-4'
								: items.length === 3
									? 'grid grid-cols-3 gap-4'
									: 'grid grid-cols-2 gap-4 xl:grid-cols-4'
							: 'flex flex-col gap-3'
					]}
				>
					{#each items as item, idx (idx)}
						<div
							class="flex items-start gap-3.5 rounded-xl border border-foreground/8 bg-background/35 p-4 transition-colors hover:bg-background/50"
						>
							<div
								class={[
									'mt-0.5 flex size-9 shrink-0 items-center justify-center rounded-full',
									item.tone === 'warning'
										? 'bg-warning/15 text-warning'
										: item.tone === 'info'
											? 'bg-secondary/80 text-foreground'
											: 'bg-primary/15 text-success'
								]}
							>
								{#if item.icon === 'warning' || item.tone === 'warning'}
									<AlertTriangle class="size-4.5" />
								{:else if item.icon === 'pace'}
									<CalendarClock class="size-4.5" />
								{:else if item.icon === 'trend'}
									<TrendingUp class="size-4.5" />
								{:else}
									<CheckCircle class="size-4.5" />
								{/if}
							</div>

							<div class="min-w-0 flex-1">
								<p class="text-[15px] font-semibold text-foreground">{item.label}</p>
								{#if item.metric}
									<p
										class={[
											'mt-1 text-lg font-bold tracking-tight tabular-nums',
											item.tone === 'warning'
												? 'text-warning'
												: item.tone === 'info'
													? 'text-foreground'
													: 'text-success'
										]}
									>
										{item.metric}
									</p>
								{/if}

								{#if item.caption}
									<p class="mt-1 text-sm leading-snug text-muted-foreground">{item.caption}</p>
								{/if}
							</div>
						</div>
					{/each}
				</div>
			{:else}
				<div
					class="mt-5 rounded-xl border border-dashed border-border/70 bg-background/30 p-4 text-sm leading-relaxed text-muted-foreground"
				>
					{emptyText}
				</div>
			{/if}
		</div>
	</div>
</section>
