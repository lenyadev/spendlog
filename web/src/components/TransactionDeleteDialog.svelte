<script lang="ts">
	import ConfirmDialog from './ConfirmDialog.svelte';
	import type { Transaction } from '#lib/api/transactions.js';

	let {
		open = $bindable(false),
		transaction = null,
		onconfirm
	}: {
		open: boolean;
		transaction: Transaction | null;
		onconfirm: (id: number) => Promise<void>;
	} = $props();

	let removing = $state(false);
	let error = $state('');

	$effect(() => {
		if (open) error = '';
	});

	async function handleConfirm() {
		if (!transaction) return;
		error = '';
		removing = true;
		try {
			await onconfirm(transaction.id);
			open = false;
		} catch {
			error = 'Не удалось удалить операцию';
		} finally {
			removing = false;
		}
	}
</script>

<ConfirmDialog
	bind:open
	title="Удалить операцию?"
	description="Это действие нельзя отменить."
	busy={removing}
	{error}
	onconfirm={handleConfirm}
/>
