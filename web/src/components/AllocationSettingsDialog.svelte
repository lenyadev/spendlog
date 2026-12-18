<script lang="ts">
	import { RotateCcw } from '@lucide/svelte';
	import { toast } from 'svelte-sonner';
	import Alert from './Alert.svelte';
	import GroupDot from './GroupDot.svelte';
	import * as Dialog from '#lib/components/ui/dialog/index.js';
	import { Button } from '#lib/components/ui/button/index.js';
	import { Input } from '#lib/components/ui/input/index.js';
	import { Label } from '#lib/components/ui/label/index.js';
	import { ValidationError } from '#lib/api/errors.js';
	import { updateUserSettings, type UserSettings } from '#lib/api/users.js';
	import { CATEGORY_GROUP_MAP } from '#lib/constants/categoryGroups.js';

	type Props = {
		open: boolean;
		initial: { needs: number; wants: number; future: number };
		onsaved?: (settings: UserSettings) => void | Promise<void>;
	};

	let { open = $bindable(false), initial, onsaved }: Props = $props();

	let needs = $state(50);
	let wants = $state(30);
	let future = $state(20);
	let busy = $state(false);
	let error = $state('');

	const PRESETS = [
		{ label: '50 / 30 / 20', values: [50, 30, 20] as const },
		{ label: '60 / 20 / 20', values: [60, 20, 20] as const },
		{ label: '70 / 20 / 10', values: [70, 20, 10] as const }
	];

	$effect(() => {
		if (open) {
			needs = initial.needs;
			wants = initial.wants;
			future = initial.future;
			error = '';
		}
	});

	const total = $derived((Number(needs) || 0) + (Number(wants) || 0) + (Number(future) || 0));
	const remaining = $derived(100 - total);
	const isValid = $derived(
		Number.isInteger(needs) &&
			Number.isInteger(wants) &&
			Number.isInteger(future) &&
			needs >= 0 &&
			wants >= 0 &&
			future >= 0 &&
			total === 100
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
			const updated = await updateUserSettings({
				needs_percent: needs,
				wants_percent: wants,
				future_percent: future
			});
			toast.success('Пропорции бюджета обновлены');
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
	<Dialog.Content class="sm:max-w-md">
		<Dialog.Header>
			<Dialog.Title>Пропорции бюджета</Dialog.Title>
			<Dialog.Description>
				Задайте целевое распределение дохода по группам. В сумме должно получиться 100%.
			</Dialog.Description>
		</Dialog.Header>

		<form class="grid gap-4" onsubmit={handleSubmit}>
			<!-- Быстрые пресеты -->
			<div class="flex flex-wrap items-center gap-1.5">
				<span class="mr-1 text-xs text-muted-foreground">Пресеты:</span>
				{#each PRESETS as preset (preset.label)}
					{@const active =
						needs === preset.values[0] && wants === preset.values[1] && future === preset.values[2]}
					<Button
						type="button"
						variant={active ? 'secondary' : 'outline'}
						size="sm"
						class="h-7 px-2.5 text-xs tabular-nums"
						disabled={busy}
						onclick={() => applyPreset(preset.values[0], preset.values[1], preset.values[2])}
					>
						{preset.label}
					</Button>
				{/each}
			</div>

			<!-- Поля групп -->
			<div class="grid gap-3">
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
			</div>

			<!-- Индикатор суммы -->
			<div
				class="flex items-center justify-between rounded-lg border px-3 py-2 text-sm tabular-nums {total ===
				100
					? 'border-success/30 bg-success/10 text-success'
					: 'border-warning/40 bg-warning/10 text-warning'}"
			>
				<span>Сумма долей</span>
				<span class="font-semibold">
					{total}%
					{#if remaining !== 0}
						<span class="font-normal">
							({remaining > 0 ? `осталось ${remaining}%` : `лишние ${Math.abs(remaining)}%`})
						</span>
					{/if}
				</span>
			</div>

			<Alert message={error} />

			<Dialog.Footer class="flex-row justify-between gap-2 sm:justify-between">
				<Button
					type="button"
					variant="ghost"
					size="sm"
					class="gap-1.5 text-muted-foreground"
					disabled={busy || (needs === 50 && wants === 30 && future === 20)}
					onclick={() => applyPreset(50, 30, 20)}
				>
					<RotateCcw class="size-3.5" />
					<span>50 / 30 / 20</span>
				</Button>
				<div class="flex gap-2">
					<Button type="button" variant="outline" disabled={busy} onclick={() => (open = false)}>
						Отмена
					</Button>
					<Button type="submit" disabled={busy || !isValid}>
						{busy ? 'Сохранение...' : 'Сохранить'}
					</Button>
				</div>
			</Dialog.Footer>
		</form>
	</Dialog.Content>
</Dialog.Root>
