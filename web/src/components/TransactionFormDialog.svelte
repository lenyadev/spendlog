<script lang="ts">
	import { Trash } from '@lucide/svelte';
	import * as Dialog from '#lib/components/ui/dialog/index.js';
	import { Button } from '#lib/components/ui/button/index.js';
	import TransactionForm from './TransactionForm.svelte';
	import type { Category } from '#lib/api/categories.js';
	import type { Transaction, TransactionInput } from '#lib/api/transactions.js';

	let {
		open = $bindable(false),
		transaction = null,
		categories,
		onsave,
		onrequestdelete
	}: {
		open: boolean;
		transaction?: Transaction | null;
		categories: Category[];
		onsave: (input: TransactionInput, editingId?: number) => Promise<void>;
		onrequestdelete?: (transaction: Transaction) => void;
	} = $props();

	let dragY = $state(0);
	let dragging = $state(false);
	let closing = $state(false);
	let startY = 0;

	$effect(() => {
		if (open) {
			dragY = 0;
			dragging = false;
			closing = false;
		}
	});

	function handleTouchStart(e: TouchEvent) {
		if (closing) return;
		startY = e.touches[0].clientY;
		dragging = true;
	}

	function handleTouchMove(e: TouchEvent) {
		if (!dragging) return;
		const delta = e.touches[0].clientY - startY;
		dragY = Math.max(0, delta);
	}

	function handleTouchEnd() {
		if (!dragging) return;
		dragging = false;
		if (dragY > 80) {
			closing = true;
			setTimeout(() => {
				open = false;
			}, 180);
		} else {
			dragY = 0;
		}
	}

	async function handleSubmit(input: TransactionInput) {
		await onsave(input, transaction?.id);
		open = false;
	}

	function handleDeleteClick() {
		if (!transaction) return;
		const target = transaction;
		open = false;
		onrequestdelete?.(target);
	}
</script>

<Dialog.Root bind:open>
	<Dialog.Content
		style={dragging
			? `transform: translateY(${dragY}px); transition: none;`
			: closing
				? 'transform: translateY(100%); opacity: 0; transition: transform 0.18s ease-in, opacity 0.18s ease-in;'
				: 'transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1);'}
		class="max-h-[92dvh] overflow-y-auto max-sm:top-auto max-sm:bottom-0 max-sm:left-0 max-sm:max-w-full max-sm:translate-x-0 max-sm:translate-y-0 max-sm:rounded-t-2xl max-sm:rounded-b-none max-sm:pb-[calc(1.25rem+env(safe-area-inset-bottom))] max-sm:data-[state=closed]:animate-none sm:max-w-lg max-sm:[&>button]:hidden"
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
			<Dialog.Title class="text-xl font-semibold tracking-tight">
				{transaction ? 'Редактировать операцию' : 'Новая операция'}
			</Dialog.Title>
		</Dialog.Header>

		{#key transaction?.id ?? 'new'}
			<TransactionForm
				{categories}
				initial={transaction ?? undefined}
				submitLabel={transaction ? 'Сохранить' : 'Добавить'}
				onsubmit={handleSubmit}
				oncancel={() => (open = false)}
			/>
		{/key}

		{#if transaction && onrequestdelete}
			<div class="border-t pt-3">
				<Button
					type="button"
					variant="ghost"
					size="sm"
					class="w-full justify-start gap-2 text-destructive hover:bg-destructive/10 hover:text-destructive"
					onclick={handleDeleteClick}
				>
					<Trash class="size-4" />
					Удалить операцию
				</Button>
			</div>
		{/if}
	</Dialog.Content>
</Dialog.Root>
