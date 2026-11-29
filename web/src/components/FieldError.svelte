<script lang="ts">
  type Props = { id: string; message?: string };
  let { id, message = '' }: Props = $props();
</script>

{#if message}
  <p {id} class="text-destructive text-sm">{message}</p>
{/if}
