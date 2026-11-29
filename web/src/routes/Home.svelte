<script lang="ts">
  import { onMount } from 'svelte';
  import { LoaderCircle } from '@lucide/svelte';
  import Alert from '../components/Alert.svelte';
  import * as Card from '$lib/components/ui/card';
  import { request } from '$lib/api/client';
  import { ApiError } from '$lib/api/errors';
  import type { paths } from '$lib/api/schema';

  type Health =
    paths['/health']['get']['responses']['200']['content']['application/json'];

  let status = $state<'loading' | 'success' | 'error'>('loading');
  let data = $state<Health | null>(null);
  let errorMessage = $state('');

  onMount(async () => {
    try {
      data = await request<Health>('GET', '/health');
      status = 'success';
    } catch (e) {
      errorMessage =
        e instanceof ApiError
          ? `Ошибка ${e.status}: ${e.message}`
          : 'Бэкенд недоступен';
      status = 'error';
    }
  });
</script>

<Card.Root>
  <Card.Header>
    <Card.Title>Состояние бэкенда</Card.Title>
  </Card.Header>
  <Card.Content>
    {#if status === 'loading'}
      <LoaderCircle class="text-primary size-5 animate-spin" />
    {:else if status === 'error'}
      <Alert message={errorMessage} />
    {:else}
      <pre
        class="bg-muted overflow-x-auto rounded-md p-3 text-sm">{JSON.stringify(
          data,
          null,
          2,
        )}</pre>
    {/if}
  </Card.Content>
</Card.Root>
