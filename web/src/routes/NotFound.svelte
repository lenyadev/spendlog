<script lang="ts">
  import { Compass } from '@lucide/svelte';
  import EmptyState from '$components/EmptyState.svelte';
  import { Button } from '$lib/components/ui/button';
</script>

<EmptyState
  icon={Compass}
  title="Страница не найдена"
  description="Такого адреса нет. Возможно, ссылка устарела или в ней опечатка."
>
  <Button href="/">На главную</Button>
</EmptyState>
