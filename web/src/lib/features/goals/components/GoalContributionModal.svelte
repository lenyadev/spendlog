<script lang="ts">
	import type { Schemas } from '#lib/api/client.js';
	import { money } from '#lib/shared/utils/format.js';
	import AmountInput from '#lib/shared/components/AmountInput.svelte';
	import DateTimePicker from '#lib/shared/components/DateTimePicker.svelte';
	import { Button } from '#lib/shared/ui/button/index.js';
	import { Input } from '#lib/shared/ui/input/index.js';
	import { Label } from '#lib/shared/ui/label/index.js';
	import * as Dialog from '#lib/shared/ui/dialog/index.js';

	interface Props {
		goal: Schemas['GoalRead'];
		onsave: (
			goalId: number,
			payload: { amount: string; date: string; comment: string | null }
		) => Promise<void>;
		onclose: () => void;
	}

	let { goal, onsave, onclose }: Props = $props();

	let amount = $state('');
	let date = $state(new Date());
	let comment = $state('');
	let error = $state('');
	let pending = $state(false);

	const remaining = $derived(Math.max(0, Number(goal.target_amount) - Number(goal.current_amount)));

	async function submit(e: SubmitEvent) {
		e.preventDefault();
		pending = true;
		error = '';
		try {
			await onsave(goal.id, {
				amount,
				date: date.toISOString(),
				comment: comment.trim() || null
			});
			onclose();
		} catch (err) {
			error = err instanceof Error ? err.message : 'Не удалось пополнить цель';
		} finally {
			pending = false;
		}
	}
</script>

<Dialog.Root open onOpenChange={(open) => !open && onclose()}>
	<Dialog.Content class="max-w-md rounded-2xl p-6 sm:max-w-md">
		<Dialog.Header>
			<Dialog.Title class="text-xl font-bold tracking-tight text-foreground">
				Пополнить цель
			</Dialog.Title>
			<Dialog.Description class="text-sm text-muted-foreground">
				{goal.name} · Осталось {money(remaining)}
			</Dialog.Description>
		</Dialog.Header>

		<form class="flex flex-col gap-3.5" onsubmit={submit}>
			<div class="flex flex-col gap-1.5">
				<Label for="contrib-amount" class="text-sm font-medium text-muted-foreground">
					Сумма взноса
				</Label>
				<AmountInput id="contrib-amount" required bind:value={amount} class="text-success" />
			</div>

			<div class="flex flex-col gap-1.5">
				<Label class="text-sm font-medium text-muted-foreground">Дата</Label>
				<DateTimePicker bind:value={date} />
			</div>

			<div class="flex flex-col gap-1.5">
				<Label for="contrib-comment" class="text-sm font-medium text-muted-foreground">
					Комментарий <span class="font-normal text-muted-foreground/70">(необязательно)</span>
				</Label>
				<Input
					id="contrib-comment"
					placeholder="Например: С аванса"
					bind:value={comment}
					class="h-10 rounded-xl border-foreground/10 bg-background/45 px-3 text-[15px]"
				/>
			</div>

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
					{pending ? 'Пополнение…' : 'Пополнить'}
				</Button>
			</Dialog.Footer>
		</form>
	</Dialog.Content>
</Dialog.Root>
