<script lang="ts">
	import * as AlertDialog from '#lib/shared/ui/alert-dialog/index.js';

	interface Props {
		open: boolean;
		title: string;
		description?: string;
		confirmLabel?: string;
		onconfirm: () => void | Promise<void>;
		oncancel: () => void;
	}

	let {
		open,
		title,
		description = 'Действие нельзя отменить.',
		confirmLabel = 'Удалить',
		onconfirm,
		oncancel
	}: Props = $props();
</script>

<AlertDialog.Root {open} onOpenChange={(next) => !next && oncancel()}>
	<AlertDialog.Content>
		<AlertDialog.Header>
			<AlertDialog.Title class="text-xl">{title}</AlertDialog.Title>
			<AlertDialog.Description class="text-base">{description}</AlertDialog.Description>
		</AlertDialog.Header>
		<AlertDialog.Footer>
			<AlertDialog.Cancel class="text-[15px]" onclick={oncancel}>Отмена</AlertDialog.Cancel>
			<AlertDialog.Action class="text-[15px]" onclick={onconfirm}>
				{confirmLabel}
			</AlertDialog.Action>
		</AlertDialog.Footer>
	</AlertDialog.Content>
</AlertDialog.Root>
