<script lang="ts">
  import type { Snippet } from 'svelte';
  import type { Wallet } from '@lucide/svelte';

  type Props = {
    icon: typeof Wallet;
    title: string;
    description?: string;
    children?: Snippet;
  };
  let { icon: Icon, title, description = '', children }: Props = $props();
</script>

<div class="flex flex-col items-center gap-3 py-8 text-center">
  <div
    class="bg-muted text-muted-foreground flex size-12 items-center justify-center rounded-full"
  >
    <Icon class="size-6" aria-hidden="true" />
  </div>
  <div class="grid gap-1">
    <p class="font-medium">{title}</p>
    {#if description}
      <p class="text-muted-foreground max-w-sm text-sm">{description}</p>
    {/if}
  </div>
  {@render children?.()}
</div>
