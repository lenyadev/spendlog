<script lang="ts">
	import { toast } from 'svelte-sonner';
	import * as Dialog from '#lib/components/ui/dialog/index.js';
	import * as Select from '#lib/components/ui/select/index.js';
	import { Button } from '#lib/components/ui/button/index.js';
	import { Input } from '#lib/components/ui/input/index.js';
	import { Label } from '#lib/components/ui/label/index.js';
	import Alert from './Alert.svelte';
	import GroupDot from './GroupDot.svelte';
	import { ValidationError } from '#lib/api/errors.js';
	import type { UserSettings } from '#lib/api/users.js';
	import { CATEGORY_GROUP_MAP } from '#lib/constants/categoryGroups.js';
	import { saveUserSettings } from '#lib/stores/userSettings.js';

	type Props = {
		open: boolean;
		initial: {
			needs: number;
			wants: number;
			future: number;
			periodStartDay: number;
		};
		onsaved?: (settings: UserSettings) => void | Promise<void>;
	};

	let { open = $bindable(false), initial, onsaved }: Props = $props();

	const GROUPS = ['needs', 'wants', 'future'] as const;
	type GroupKey = (typeof GROUPS)[number];
	let ratios = $state<Record<GroupKey, number>>({ needs: 50, wants: 30, future: 20 });
	let periodStartDayStr = $state('1');

	let busy = $state(false);
	let error = $state('');

	// Состояние свайпа вниз (как в TransactionFormDialog)
	let dragY = $state(0);
	let dragging = $state(false);
	let closing = $state(false);
	let startY = 0;

	const PRESETS = [
		{ label: '50 / 30 / 20', values: [50, 30, 20] as const },
		{ label: '60 / 20 / 20', values: [60, 20, 20] as const },
		{ label: '70 / 20 / 10', values: [70, 20, 10] as const }
	];

	const DAYS = Array.from({ length: 28 }, (_, i) => i + 1);
	const periodStartDay = $derived(Number(periodStartDayStr));

	$effect(() => {
		if (open) {
			ratios = { needs: initial.needs, wants: initial.wants, future: initial.future };
			periodStartDayStr = String(initial.periodStartDay);
			error = '';
			dragY = 0;
			dragging = false;
			closing = false;
		}
	});

	const presetIndex = $derived(
		PRESETS.findIndex(
			(p) =>
				ratios.needs === p.values[0] &&
				ratios.wants === p.values[1] &&
				ratios.future === p.values[2]
		)
	);

	function applyPreset(n: number, w: number, f: number) {
		ratios = { needs: n, wants: w, future: f };
		error = '';
	}

	const total = $derived(
		(Number(ratios.needs) || 0) + (Number(ratios.wants) || 0) + (Number(ratios.future) || 0)
	);
	const remaining = $derived(100 - total);
	const isValid = $derived(
		Number.isInteger(ratios.needs) &&
			Number.isInteger(ratios.wants) &&
			Number.isInteger(ratios.future) &&
			ratios.needs >= 0 &&
			ratios.wants >= 0 &&
			ratios.future >= 0 &&
			total === 100
	);

	function handleTouchStart(e: TouchEvent) {
		if (closing) return;
		startY = e.touches[0].clientY;
		dragging = true;
	}

	function handleTouchMove(e: TouchEvent) {
		if (!dragging) return;
		dragY = Math.max(0, e.touches[0].clientY - startY);
	}

	function handleTouchEnd() {
		if (!dragging) return;
		dragging = false;
		if (dragY > 80) {
			closing = true;
			setTimeout(() => (open = false), 180);
		} else {
			dragY = 0;
		}
	}

	async function handleSubmit(event: SubmitEvent) {
		event.preventDefault();
		if (!isValid) return;

		busy = true;
		error = '';
		try {
			const updated = await saveUserSettings({
				needs_percent: ratios.needs,
				wants_percent: ratios.wants,
				future_percent: ratios.future,
				period_start_day: periodStartDay
			});
			toast.success('Настройки бюджета обновлены');
			open = false;
			await onsaved?.(updated);
		} catch (e) {
			if (e instanceof ValidationError) {
				error = Object.values(e.fields)[0] ?? 'Проверьте корректность значений';
			} else {
				error = 'Не удалось сохранить настройки';
			}
		} finally {
			busy = false;
		}
	}
</script>

<Dialog.Root bind:open>
	<Dialog.Content
		style={dragging
			? `transform: translateY(${dragY}px); transition: none;`
			: closing
				? 'transform: translateY(100%); opacity: 0; transition: transform 0.18s ease-in, opacity 0.18s ease-in;'
				: 'transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1);'}
		class="max-h-[92dvh] overflow-y-auto max-sm:top-auto max-sm:bottom-0 max-sm:left-0 max-sm:max-w-full max-sm:translate-x-0 max-sm:translate-y-0 max-sm:rounded-t-2xl max-sm:rounded-b-none max-sm:pb-[calc(1.25rem+env(safe-area-inset-bottom))] max-sm:data-[state=closed]:animate-none sm:max-w-md max-sm:[&>button]:hidden"
	>
		<!-- Зона захвата для свайпа вниз на мобилках -->
		<div
			role="presentation"
			ontouchstart={handleTouchStart}
			ontouchmove={handleTouchMove}
			ontouchend={handleTouchEnd}
			class="-mx-6 -mt-6 mb-1 flex cursor-grab touch-none justify-center pt-3 pb-2 active:cursor-grabbing sm:hidden"
		>
			<div class="h-1.5 w-10 rounded-full bg-muted-foreground/30"></div>
		</div>

		<Dialog.Header class="text-left">
			<Dialog.Title class="text-xl font-semibold tracking-tight">Настройки бюджета</Dialog.Title>
			<Dialog.Description class="text-sm text-muted-foreground">
				Как делить доход и с какого дня считать период. Доли в сумме должны давать 100%.
			</Dialog.Description>
		</Dialog.Header>

		<form class="grid gap-4" onsubmit={handleSubmit}>
			<!-- Пресеты: сегментный переключатель с плавающим ползунком -->
			<div
				class="relative grid grid-cols-3 rounded-lg border border-border/80 bg-muted p-1 select-none"
				role="group"
				aria-label="Пресеты долей"
			>
				<div
					aria-hidden="true"
					class="pointer-events-none absolute inset-y-1 left-1 w-[calc(33.333%-0.1667rem)] rounded-md border border-border bg-background shadow-sm transition-transform duration-300 ease-[cubic-bezier(0.32,0.72,0,1)] {presetIndex ===
					0
						? 'translate-x-0'
						: presetIndex === 1
							? 'translate-x-full'
							: presetIndex === 2
								? 'translate-x-[200%]'
								: 'opacity-0'}"
				></div>

				{#each PRESETS as preset, i (preset.label)}
					<button
						type="button"
						aria-pressed={presetIndex === i}
						class="relative z-10 cursor-pointer rounded-md py-2 text-sm font-medium tabular-nums transition-colors duration-200 {presetIndex ===
						i
							? 'text-foreground'
							: 'text-muted-foreground hover:text-foreground'}"
						disabled={busy}
						onclick={() => applyPreset(preset.values[0], preset.values[1], preset.values[2])}
					>
						{preset.label}
					</button>
				{/each}
			</div>

			<!-- Пропорции -->
			<div class="grid gap-3">
				{#each GROUPS as group (group)}
					<div class="flex items-center justify-between gap-3">
						<Label for={`ratio-${group}`} class="flex items-center gap-2">
							<GroupDot {group} />
							<span>{CATEGORY_GROUP_MAP[group].label}</span>
						</Label>
						<div class="relative w-24">
							<Input
								id={`ratio-${group}`}
								type="number"
								min={0}
								max={100}
								step={1}
								class="h-9 pr-7 text-right tabular-nums"
								bind:value={ratios[group]}
								disabled={busy}
							/>
							<span
								class="pointer-events-none absolute top-1/2 right-2.5 -translate-y-1/2 text-xs text-muted-foreground"
							>
								%
							</span>
						</div>
					</div>
				{/each}

				{#if total !== 100}
					<p class="text-xs text-warning tabular-nums">
						Сумма — {total}%.
						{remaining > 0 ? `Не распределено ${remaining}%` : `Уберите ${Math.abs(remaining)}%`}
					</p>
				{/if}
			</div>

			<!-- День старта периода -->
			<div class="grid gap-2">
				<Label for="period-start-day">День начала периода</Label>
				<Select.Root type="single" bind:value={periodStartDayStr}>
					<Select.Trigger id="period-start-day" class="w-full">
						<Select.Value />
					</Select.Trigger>
					<Select.Content>
						{#each DAYS as day (day)}
							<Select.Item value={String(day)} label="{day}-е число">
								{day}-е число
							</Select.Item>
						{/each}
					</Select.Content>
				</Select.Root>
				<p class="text-xs text-muted-foreground">
					Период идёт с {periodStartDay}-го числа до этого же дня в следующем месяце.
				</p>
			</div>

			<Alert message={error} />

			<!-- Футер как в модалке транзакций -->
			<div class="flex gap-2 pt-1">
				<Button
					type="button"
					variant="outline"
					class="h-11 flex-1 sm:flex-none"
					disabled={busy}
					onclick={() => (open = false)}
				>
					Отмена
				</Button>
				<Button type="submit" class="h-11 flex-1 sm:flex-none sm:px-6" disabled={busy || !isValid}>
					{busy ? 'Сохранение...' : 'Сохранить'}
				</Button>
			</div>
		</form>
	</Dialog.Content>
</Dialog.Root>
