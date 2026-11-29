<script lang="ts">
  import * as AlertUi from '$lib/components/ui/alert';

  type Props = {
    message: string;
    kind?: 'error' | 'success' | 'warning';
  };

  let { message, kind = 'error' }: Props = $props();

  const styles = {
    error: '',
    success: 'border-green-600/40 bg-green-50 text-green-800',
    warning: 'border-yellow-600/40 bg-yellow-50 text-yellow-800',
  };
</script>

{#if message}
  <AlertUi.Root
    variant={kind === 'error' ? 'destructive' : 'default'}
    class={styles[kind]}
  >
    <AlertUi.Description class={kind === 'error' ? '' : 'text-inherit'}>
      {message}
    </AlertUi.Description>
  </AlertUi.Root>
{/if}
