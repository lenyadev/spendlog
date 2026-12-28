<script lang="ts">
	import {
		Shield,
		Plane,
		Laptop,
		Car,
		Home,
		Target,
		Calendar,
		Ellipsis,
		Pencil,
		Trash,
		CheckCircle,
		ChevronDown,
		History
	} from '@lucide/svelte';
	import type { Schemas } from '#lib/api/client.js';
	import { money, timeLabel } from '#lib/shared/utils/format.js';
	import ConfirmDeleteDialog from '#lib/shared/components/ConfirmDeleteDialog.svelte';
	import { Button } from '#lib/shared/ui/button/index.js';
	import * as Popover from '#lib/shared/ui/popover/index.js';
	import { slide } from 'svelte/transition';
	import { cubicOut } from 'svelte/easing';

	interface Props {
		goal: Schemas['GoalRead'];
		oncontribute: (goal: Schemas['GoalRead']) => void;
		onedit: (goal: Schemas['GoalRead']) => void;
		ondelete: (goal: Schemas['GoalRead']) => void;
		onloadcontributions: (goalId: number) => Promise<Schemas['ContributionRead'][]>;
		ondeletecontribution: (goalId: number, contributionId: number) => Promise<void>;
	}

	let { goal, oncontribute, onedit, ondelete, onloadcontributions, ondeletecontribution }: Props =
		$props();

	let menuOpen = $state(false);
	let expanded = $state(false);
	let contributions = $state<Schemas['ContributionRead'][]>([]);
	let loadingContribs = $state(false);
	let contribError = $state('');
	let deleteContribId = $state<number | null>(null);

	const current = $derived(Number(goal.current_amount));
	const target = $derived(Number(goal.target_amount));
	const remaining = $derived(Math.max(0, target - current));
	const pct = $derived(Math.round(Number(goal.progress_percent)));
	const fillPct = $derived(Math.min(100, Math.max(0, pct)));
	const achieved = $derived(goal.status === 'achieved' || current >= target);

	const GoalIcon = $derived.by(() => {
		const lower = goal.name.toLowerCase();
		if (lower.includes('подушк') || lower.includes('резерв') || lower.includes('безопас')) {
			return Shield;
		}
		if (lower.includes('отпуск') || lower.includes('путешеств') || lower.includes('поездк')) {
			return Plane;
		}
		if (lower.includes('ноутбук') || lower.includes('макбук') || lower.includes('комп')) {
			return Laptop;
		}
		if (lower.includes('машин') || lower.includes('авто')) {
			return Car;
		}
		if (lower.includes('квартир') || lower.includes('дом') || lower.includes('ремонт')) {
			return Home;
		}
		return Target;
	});

	function formatDate(iso: string): string {
		return new Date(iso).toLocaleDateString('ru-RU', {
			day: 'numeric',
			month: 'long',
			year: 'numeric'
		});
	}

	const subtitle = $derived.by(() => {
		if (achieved) return 'Цель достигнута';
		if (goal.deadline) return `До ${formatDate(goal.deadline)}`;
		if (goal.predicted_completion_date) {
			return `Прогноз: ${formatDate(goal.predicted_completion_date)}`;
		}
		return 'Без срока';
	});

	const recommendedMonthly = $derived.by(() => {
		if (achieved || remaining <= 0) return null;
		if (goal.deadline) {
			const now = new Date();
			const end = new Date(goal.deadline);
			const monthsLeft = Math.max(
				1,
				(end.getFullYear() - now.getFullYear()) * 12 +
					(end.getMonth() - now.getMonth()) +
					(end.getDate() > now.getDate() ? 1 : 0)
			);
			return Math.ceil(remaining / monthsLeft);
		}
		if (goal.average_rate && Number(goal.average_rate) > 0) {
			return Math.round(Number(goal.average_rate));
		}
		return null;
	});

	async function fetchContributions() {
		loadingContribs = true;
		contribError = '';
		try {
			contributions = await onloadcontributions(goal.id);
		} catch (e) {
			contribError = e instanceof Error ? e.message : 'Не удалось загрузить историю';
		} finally {
			loadingContribs = false;
		}
	}

	async function toggleExpand() {
		expanded = !expanded;
		if (expanded) {
			await fetchContributions();
		}
	}

	async function confirmDeleteContrib() {
		if (deleteContribId === null) return;
		const cid = deleteContribId;
		deleteContribId = null;
		await ondeletecontribution(goal.id, cid);
		if (expanded) {
			await fetchContributions();
		}
	}

	$effect(() => {
		void goal.current_amount;
		if (expanded) {
			void fetchContributions();
		}
	});
</script>

<article class="apple-glass apple-glass-interactive overflow-hidden rounded-2xl transition-colors">
	<!-- Основная строка карточки -->
	<div
		role="button"
		tabindex="0"
		aria-expanded={expanded}
		onclick={toggleExpand}
		onkeydown={(e) => (e.key === 'Enter' || e.key === ' ') && (e.preventDefault(), toggleExpand())}
		class="grid cursor-pointer grid-cols-[17rem_1px_1fr_auto] items-center gap-6 px-6 py-5 select-none"
	>
		<!-- Левая часть: иконка, название и дата -->
		<div class="flex min-w-0 items-center gap-3.5">
			<GoalIcon class="size-5.5 shrink-0 text-muted-foreground" />

			<div class="min-w-0">
				<h2 class="truncate text-lg font-bold tracking-tight text-foreground">{goal.name}</h2>
				<p class="mt-1 flex items-center gap-1.5 text-sm text-muted-foreground">
					<Calendar class="size-3.5 shrink-0" />
					<span class="truncate">{subtitle}</span>
				</p>
			</div>
		</div>

		<!-- Вертикальный разделитель -->
		<div class="h-12 w-px bg-foreground/10"></div>

		<!-- Центр: суммы, процент, прогресс-бар и рекомендуемый взнос -->
		<div class="flex min-w-0 flex-col gap-2">
			<div class="flex items-baseline justify-between gap-4 tabular-nums">
				<div class="flex items-baseline gap-1.5 text-[15px]">
					<span class="font-bold text-foreground">{money(current)}</span>
					<span class="text-muted-foreground">из {money(target)}</span>
				</div>

				<span class="text-[15px] font-bold text-muted-foreground">{pct}%</span>
			</div>

			<div class="h-2.5 w-full overflow-hidden rounded-full bg-secondary/70">
				<div
					class="ease-apple h-full rounded-full bg-primary transition-[width] duration-500"
					style:width="{fillPct}%"
				></div>
			</div>

			<p class="text-sm text-muted-foreground tabular-nums">
				{#if achieved}
					Цель полностью накоплена
				{:else if recommendedMonthly !== null}
					Рекомендуемый взнос:
					<span class="font-medium text-foreground/85">{money(recommendedMonthly)} / мес.</span>
				{:else}
					Осталось накопить:
					<span class="font-medium text-foreground/85">{money(remaining)}</span>
				{/if}
			</p>
		</div>

		<!-- Правая часть: кнопка «Пополнить», меню и шеврон раскрытия -->
		<!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions -->
		<div class="flex shrink-0 items-center gap-2 pl-2" onclick={(e) => e.stopPropagation()}>
			{#if achieved}
				<span
					class="inline-flex items-center gap-1.5 rounded-xl bg-primary/15 px-3.5 py-2 text-sm font-semibold text-success"
				>
					<CheckCircle class="size-4" />
					<span>Выполнено</span>
				</span>
			{:else}
				<Button
					variant="ghost"
					onclick={() => oncontribute(goal)}
					class="h-10 rounded-xl border border-foreground/10 bg-foreground/5 px-4 text-[15px] font-semibold hover:bg-foreground/10"
				>
					Пополнить
				</Button>
			{/if}

			<Popover.Root bind:open={menuOpen}>
				<Popover.Trigger
					aria-label="Действия с целью"
					class="flex size-9 items-center justify-center rounded-xl text-muted-foreground transition-colors hover:bg-foreground/8 hover:text-foreground"
				>
					<Ellipsis class="size-5" />
				</Popover.Trigger>
				<Popover.Content align="end" sideOffset={6} class="w-56 p-1.5">
					<button
						type="button"
						onclick={() => {
							menuOpen = false;
							onedit(goal);
						}}
						class="flex w-full items-center gap-3 rounded-lg px-3 py-2 text-left text-[15px] font-medium text-foreground transition-colors hover:bg-foreground/8 focus:outline-none"
					>
						<Pencil class="size-4 shrink-0 text-muted-foreground" />
						<span>Редактировать</span>
					</button>
					<button
						type="button"
						onclick={() => {
							menuOpen = false;
							ondelete(goal);
						}}
						class="flex w-full items-center gap-3 rounded-lg px-3 py-2 text-left text-[15px] font-medium text-destructive transition-colors hover:bg-destructive/15 focus:outline-none"
					>
						<Trash class="size-4 shrink-0" />
						<span>Удалить</span>
					</button>
				</Popover.Content>
			</Popover.Root>

			<button
				type="button"
				aria-label="Показать историю взносов"
				onclick={toggleExpand}
				class="flex size-9 items-center justify-center rounded-xl text-muted-foreground transition-colors hover:bg-foreground/8 hover:text-foreground"
			>
				<ChevronDown
					class={['size-4.5 transition-transform duration-200', expanded && 'rotate-180']}
				/>
			</button>
		</div>
	</div>

	<!-- Раскрывающаяся история взносов -->
	{#if expanded}
		<div
			transition:slide={{ duration: 220, easing: cubicOut }}
			class="border-t border-foreground/8 bg-background/25 px-6 py-4"
		>
			<div class="flex items-center gap-2 text-sm font-semibold text-muted-foreground">
				<History class="size-4" />
				<span>История взносов</span>
				{#if contributions.length > 0}
					<span
						class="rounded-full bg-secondary/80 px-2 py-0.5 text-xs text-foreground tabular-nums"
					>
						{contributions.length}
					</span>
				{/if}
			</div>

			{#if loadingContribs && !contributions.length}
				<p class="py-4 text-sm text-muted-foreground">Загрузка истории…</p>
			{:else if contribError}
				<p class="py-3 text-sm font-medium text-destructive">{contribError}</p>
			{:else if contributions.length === 0}
				<p class="py-3 text-sm text-muted-foreground">
					Взносов по этой цели пока не было. Нажмите «Пополнить», чтобы внести первый.
				</p>
			{:else}
				<div
					class="mt-3 divide-y divide-foreground/6 overflow-hidden rounded-xl border border-foreground/8 bg-background/35"
				>
					{#each contributions as item (item.id)}
						{@const d = new Date(item.date)}
						<div
							class="group grid grid-cols-[13rem_1fr_10rem_2.5rem] items-center gap-4 px-4 py-3 text-[15px] transition-colors hover:bg-foreground/[0.03]"
						>
							<span class="text-sm font-medium text-muted-foreground tabular-nums">
								{d.toLocaleDateString('ru-RU', {
									day: 'numeric',
									month: 'short',
									year: 'numeric'
								})},
								{timeLabel(d)}
							</span>

							<span class="truncate font-medium text-foreground">
								{item.comment || 'Пополнение цели'}
							</span>

							<span class="text-right font-bold text-success tabular-nums">
								+{money(Number(item.amount))}
							</span>

							<div class="flex justify-end">
								<button
									type="button"
									aria-label="Удалить взнос"
									onclick={() => (deleteContribId = item.id)}
									class="flex size-8 items-center justify-center rounded-lg text-muted-foreground opacity-0 transition-all group-hover:opacity-100 hover:bg-destructive/15 hover:text-destructive"
								>
									<Trash class="size-4" />
								</button>
							</div>
						</div>
					{/each}
				</div>
			{/if}
		</div>
	{/if}
</article>

<ConfirmDeleteDialog
	open={deleteContribId !== null}
	title="Удалить взнос?"
	description="Сумма цели уменьшится на величину этого взноса."
	onconfirm={confirmDeleteContrib}
	oncancel={() => (deleteContribId = null)}
/>
