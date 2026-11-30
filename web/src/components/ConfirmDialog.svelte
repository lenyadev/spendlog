<script lang="ts">
  import * as AlertDialog from '$lib/components/ui/alert-dialog';
  import { Button } from '$lib/components/ui/button';

  type Props = {
    open: boolean;
    title: string;
    description?: string;
    confirmLabel?: string;
    busy?: boolean;
    error?: string;
    onconfirm: () => void;
  };

  let {
    open = $bindable(false),
    title,
    description = '',
    confirmLabel = 'Удалить',
    busy = false,
    error = '',
    onconfirm,
  }: Props = $props();
</script>

<AlertDialog.Root bind:open>
  <AlertDialog.Content>
    <AlertDialog.Header>
      <AlertDialog.Title>{title}</AlertDialog.Title>
      {#if description}
        <AlertDialog.Description>{description}</AlertDialog.Description>
      {/if}
    </AlertDialog.Header>
    {#if error}
      <p role="alert" class="text-destructive text-sm">{error}</p>
    {/if}
    <AlertDialog.Footer>
      <AlertDialog.Cancel disabled={busy}>Отмена</AlertDialog.Cancel>
      <Button variant="destructive" disabled={busy} onclick={onconfirm}>
        {busy ? 'Удаление...' : confirmLabel}
      </Button>
    </AlertDialog.Footer>
  </AlertDialog.Content>
</AlertDialog.Root>
