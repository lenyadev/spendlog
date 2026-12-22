<script lang="ts">
	import { untrack } from 'svelte';
	import Alert from './Alert.svelte';
	import { Button } from '#lib/components/ui/button/index.js';
	import { Input } from '#lib/components/ui/input/index.js';
	import { Label } from '#lib/components/ui/label/index.js';
	import { ApiError, ValidationError } from '#lib/api/errors.js';
	import FieldError from './FieldError.svelte';
	import { normalizeAmount } from '#lib/money.js';

	type Props = {
		current: string | null;
		currentRollover?: boolean;
		onsubmit: (amount: string, rollover: boolean) => Promise<void>;
		oncancel?: () => void;
	};
	let { current, currentRollover = false, onsubmit, oncancel }: Props = $props();

	let amount = $state(untrack(() => current ?? ''));
	let rollover = $state(untrack(() => currentRollover));
	let fieldError = $state('');
	let formError = $state('');
	let busy = $state(false);

	async function handleSubmit(event: SubmitEvent) {
		event.preventDefault();
		formError = '';

		const normalized = normalizeAmount(amount);
		if (normalized === null) {
			fieldError = 'Введите сумму, например 50000 или 50000,50';
			return;
		}
		fieldError = '';

		busy = true;
		try {
			await onsubmit(normalized, rollover);
		} catch (e) {
			if (e instanceof ValidationError) {
				fieldError = e.fields.amount ?? 'Некорректная сумма';
			} else if (e instanceof ApiError && e.status === 409) {
				formError = 'Лимит на этот месяц уже задан. Обновите страницу';
			} else if (e instanceof ApiError) {
				formError = e.message;
			} else {
				formError = 'Бэкенд недоступен';
			}
		} finally {
			busy = false;
		}
	}
</script>

<!-- svelte-ignore a11y_no_noninteractive_element_interactions -->
<form
	class="grid gap-3"
	onsubmit={handleSubmit}
	onkeydown={(e) => e.key === 'Escape' && oncancel?.()}
>
	<Alert message={formError} />

	<div class="grid gap-1.5">
		<Label for="limit-amount">Сумма лимита на месяц</Label>
		<div class="flex flex-wrap items-center gap-2">
			<Input
				id="limit-amount"
				class="min-w-0 flex-1 sm:max-w-xs"
				inputmode="decimal"
				placeholder="0,00"
				autocomplete="off"
				aria-invalid={!!fieldError}
				bind:value={amount}
			/>
			<Button type="submit" class="shrink-0" disabled={busy}>
				{busy ? 'Сохранение...' : current === null ? 'Установить' : 'Сохранить'}
			</Button>
			{#if oncancel}
				<Button type="button" variant="ghost" class="shrink-0" onclick={oncancel}>Отмена</Button>
			{/if}
		</div>
		<FieldError id="limit-amount-error" message={fieldError} />
	</div>

	<label class="flex cursor-pointer items-center gap-2.5 text-sm select-none">
		<input
			type="checkbox"
			bind:checked={rollover}
			class="size-4 rounded border-border accent-primary"
		/>
		<span class="text-muted-foreground">Переносить остаток на следующий месяц</span>
	</label>
</form>
