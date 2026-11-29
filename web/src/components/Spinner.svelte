<script lang="ts">
  import { LoaderCircle } from '@lucide/svelte';
</script>

<div
  role="status"
  class="text-muted-foreground flex items-center gap-2 text-sm"
>
  <LoaderCircle class="text-primary size-5 animate-spin" aria-hidden="true" />
  <span>Загрузка...</span>
</div>
