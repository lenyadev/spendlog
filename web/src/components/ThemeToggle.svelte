<script lang="ts">
  import { Moon, Sun } from '@lucide/svelte';
  import { Button } from '$lib/components/ui/button';
  import { theme, toggleTheme } from '$lib/stores/theme';

  type Props = { labeled?: boolean };
  let { labeled = false }: Props = $props();

  const label = $derived(
    $theme === 'dark' ? 'Включить светлую тему' : 'Включить тёмную тему',
  );
</script>

{#if labeled}
  <Button
    variant="ghost"
    class="text-muted-foreground justify-start gap-3"
    onclick={toggleTheme}
  >
    {#if $theme === 'dark'}<Sun class="size-5" />{:else}<Moon
        class="size-5"
      />{/if}
    {$theme === 'dark' ? 'Светлая тема' : 'Тёмная тема'}
  </Button>
{:else}
  <Button variant="ghost" size="icon" aria-label={label} onclick={toggleTheme}>
    {#if $theme === 'dark'}<Sun class="size-5" />{:else}<Moon
        class="size-5"
      />{/if}
  </Button>
{/if}
