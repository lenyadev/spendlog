<script lang="ts">
	import type { Schemas } from '#lib/api/client.js';
	import AmountInput from '#lib/shared/components/AmountInput.svelte';
	import DateTimePicker from '#lib/shared/components/DateTimePicker.svelte';
	import { Button } from '#lib/shared/ui/button/index.js';
	import { Input } from '#lib/shared/ui/input/index.js';
	import { Label } from '#lib/shared/ui/label/index.js';
	import * as Dialog from '#lib/shared/ui/dialog/index.js';

	interface Props {
		editing?: Schemas['GoalRead'] | null;
		onsave: (payload: {
			name: string;
			target_amount: string;
			deadline: string | null;
		}) => Promise<void>;
		onclose: () => void;
	}

	let { editing = null, onsave, onclose }: Props = $props();

	function initialState(item: Schemas['GoalRead'] | null) {
		const nextYear = new Date();
		nextYear.setFullYear(nextYear.getFullYear() + 1);
		return {
			name: item?.name ?? '',
			amount: item ? String(item.target_amount) : '',
			hasDeadline: Boolean(item?.deadline),
			deadline: item?.deadline ? new Date(item.deadline) : nextYear
		};
	}

	const isEdit = $derived(editing !== null);
	// svelte-ignore state_referenced_locally
	const init = initialState(editing);

	let name = $state(init.name);
	let targetAmount = $state(init.amount);
	let hasDeadline = $state(init.hasDeadline);
	let deadline = $state(init.deadline);
	let error = $state('');
	let pending = $state(false);

	function toDeadlineIso(d: Date): string {
		const endOfDay = new Date(d.getFullYear(), d.getMonth(), d.getDate(), 23, 59, 59);
		return endOfDay.toISOString();
	}

	async function submit(e: SubmitEvent) {
		e.preventDefault();
		if (!name.trim()) {
			error = 'Введите название цели';
			return;
		}
		pending = true;
		error = '';
		try {
			await onsave({
				name: name.trim(),
				target_amount: targetAmount,
				deadline: hasDeadline ? toDeadlineIso(deadline) : null
			});
			onclose();
		} catch (err) {
			error = err instanceof Error ? err.message : 'Не удалось сохранить цель';
		} finally {
			pending = false;
		}
	}
</script>

<Dialog.Root open onOpenChange={(open) => !open && onclose()}>
	<Dialog.Content class="max-w-md rounded-2xl p-6 sm:max-w-md">
		<Dialog.Header>
			<Dialog.Title class="text-xl font-bold tracking-tight text-foreground">
				{isEdit ? 'Редактировать цель' : 'Новая цель'}
			</Dialog.Title>
		</Dialog.Header>

		<form class="flex flex-col gap-3.5" onsubmit={submit}>
			<div class="flex flex-col gap-1.5">
				<Label for="goal-name" class="text-sm font-medium text-muted-foreground">Название</Label>
				<Input
					id="goal-name"
					placeholder="Например: Подушка безопасности"
					required
					bind:value={name}
					class="h-10 rounded-xl border-foreground/10 bg-background/45 px-3 text-[15px]"
				/>
			</div>

			<div class="flex flex-col gap-1.5">
				<Label for="goal-amount" class="text-sm font-medium text-muted-foreground">
					Целевая сумма
				</Label>
				<AmountInput id="goal-amount" required bind:value={targetAmount} />
			</div>

			<label
				class="flex cursor-pointer items-center justify-between gap-3 rounded-xl border border-foreground/8 bg-background/40 px-3.5 py-2.5 transition-colors hover:bg-background/60"
			>
				<div>
					<p class="text-sm font-semibold text-foreground">Указать желаемый срок</p>
					<p class="text-xs text-muted-foreground">Поможет рассчитать нужный темп накоплений</p>
				</div>
				<input type="checkbox" bind:checked={hasDeadline} class="size-4.5 accent-primary" />
			</label>

			{#if hasDeadline}
				<div class="flex flex-col gap-1.5">
					<Label class="text-sm font-medium text-muted-foreground">Дата достижения</Label>
					<DateTimePicker bind:value={deadline} withTime={false} />
				</div>
			{/if}

			{#if error}
				<p
					class="rounded-xl bg-destructive/15 px-3 py-2 text-sm font-medium text-destructive"
					role="alert"
				>
					{error}
				</p>
			{/if}

			<Dialog.Footer class="mt-1 gap-2 sm:justify-end">
				<Button
					type="button"
					variant="ghost"
					class="h-10 rounded-xl border border-foreground/10 bg-foreground/5 px-4 text-[15px] font-semibold hover:bg-foreground/10"
					onclick={onclose}
				>
					Отмена
				</Button>
				<Button
					type="submit"
					disabled={pending}
					class="h-10 rounded-xl px-5 text-[15px] font-semibold text-white"
				>
					{pending ? 'Сохранение…' : 'Сохранить'}
				</Button>
			</Dialog.Footer>
		</form>
	</Dialog.Content>
</Dialog.Root>
