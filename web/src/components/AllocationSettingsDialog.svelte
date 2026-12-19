<script lang="ts">
	import { toast } from 'svelte-sonner';
	import Alert from './Alert.svelte';
	import GroupDot from './GroupDot.svelte';
	import * as Dialog from '#lib/components/ui/dialog/index.js';
	import * as Select from '#lib/components/ui/select/index.js';
	import { Button } from '#lib/components/ui/button/index.js';
	import { Input } from '#lib/components/ui/input/index.js';
	import { Label } from '#lib/components/ui/label/index.js';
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

	let needs = $state(50);
	let wants = $state(30);
	let future = $state(20);
	let periodStartDayStr = $state('1');
	let busy = $state(false);
	let error = $state('');

	const PRESETS = [
		{ label: '50 / 30 / 20', values: [50, 30, 20] as const },
		{ label: '60 / 20 / 20', values: [60, 20, 20] as const },
		{ label: '70 / 20 / 10', values: [70, 20, 10] as const }
	];

	const DAYS = Array.from({ length: 28 }, (_, i) => i + 1);
	const periodStartDay = $derived(Number(periodStartDayStr));

	$effect(() => {
		if (open) {
			needs = initial.needs;
			wants = initial.wants;
			future = initial.future;
			periodStartDayStr = String(initial.periodStartDay);
			error = '';
		}
	});

	const total = $derived((Number(needs) || 0) + (Number(wants) || 0) + (Number(future) || 0));
	const remaining = $derived(100 - total);
	const isValid = $derived(
		Number.isInteger(needs) && Number.isInteger(wants) && Number.isInteger(future) && total === 100
	);

	function applyPreset(n: number, w: number, f: number) {
		needs = n;
		wants = w;
		future = f;
		error = '';
	}

	async function handleSubmit(event: SubmitEvent) {
		event.preventDefault();
		if (!isValid) return;

		busy = true;
		error = '';
		try {
			const updated = await saveUserSettings({
				needs_percent: needs,
				wants_percent: wants,
				future_percent: future,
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
	<Dialog.Content class="sm:max-w-sm">
		<Dialog.Header>
			<Dialog.Title>Настройки бюджета</Dialog.Title>
			<Dialog.Description>Как делить доход и с какого дня считать период.</Dialog.Description>
		</Dialog.Header>

		<form class="grid gap-5" onsubmit={handleSubmit}>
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

			<!-- Пропорции -->
			<div class="grid gap-3">
				<Label>Распределение дохода</Label>

				<div class="flex gap-1">
					{#each PRESETS as preset (preset.label)}
						{@const active =
							needs === preset.values[0] &&
							wants === preset.values[1] &&
							future === preset.values[2]}
						<Button
							type="button"
							variant={active ? 'secondary' : 'ghost'}
							size="sm"
							class="h-8 flex-1 rounded-md border border-border/60 px-2 text-xs tabular-nums {active
								? ''
								: 'text-muted-foreground'}"
							disabled={busy}
							onclick={() => applyPreset(preset.values[0], preset.values[1], preset.values[2])}
						>
							{preset.label}
						</Button>
					{/each}
				</div>

				<div class="flex items-center justify-between gap-3">
					<Label for="ratio-needs" class="flex items-center gap-2">
						<GroupDot group="needs" />
						<span>{CATEGORY_GROUP_MAP.needs.label}</span>
					</Label>
					<div class="relative w-24">
						<Input
							id="ratio-needs"
							type="number"
							min={0}
							max={100}
							step={1}
							class="h-9 pr-7 text-right tabular-nums"
							bind:value={needs}
							disabled={busy}
						/>
						<span
							class="pointer-events-none absolute top-1/2 right-2.5 -translate-y-1/2 text-xs text-muted-foreground"
						>
							%
						</span>
					</div>
				</div>

				<div class="flex items-center justify-between gap-3">
					<Label for="ratio-wants" class="flex items-center gap-2">
						<GroupDot group="wants" />
						<span>{CATEGORY_GROUP_MAP.wants.label}</span>
					</Label>
					<div class="relative w-24">
						<Input
							id="ratio-wants"
							type="number"
							min={0}
							max={100}
							step={1}
							class="h-9 pr-7 text-right tabular-nums"
							bind:value={wants}
							disabled={busy}
						/>
						<span
							class="pointer-events-none absolute top-1/2 right-2.5 -translate-y-1/2 text-xs text-muted-foreground"
						>
							%
						</span>
					</div>
				</div>

				<div class="flex items-center justify-between gap-3">
					<Label for="ratio-future" class="flex items-center gap-2">
						<GroupDot group="future" />
						<span>{CATEGORY_GROUP_MAP.future.label}</span>
					</Label>
					<div class="relative w-24">
						<Input
							id="ratio-future"
							type="number"
							min={0}
							max={100}
							step={1}
							class="h-9 pr-7 text-right tabular-nums"
							bind:value={future}
							disabled={busy}
						/>
						<span
							class="pointer-events-none absolute top-1/2 right-2.5 -translate-y-1/2 text-xs text-muted-foreground"
						>
							%
						</span>
					</div>
				</div>

				{#if total !== 100}
					<p class="text-xs text-warning tabular-nums">
						Сумма — {total}%.
						{remaining > 0 ? `Не распределено ${remaining}%` : `Уберите ${Math.abs(remaining)}%`}
					</p>
				{/if}
			</div>

			<Alert message={error} />

			<Dialog.Footer class="flex-row justify-end gap-2">
				<Button type="button" variant="outline" disabled={busy} onclick={() => (open = false)}>
					Отмена
				</Button>
				<Button type="submit" disabled={busy || !isValid}>
					{busy ? 'Сохранение...' : 'Сохранить'}
				</Button>
			</Dialog.Footer>
		</form>
	</Dialog.Content>
</Dialog.Root>
