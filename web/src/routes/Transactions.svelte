<script lang="ts">
  import { onMount } from 'svelte';
  import { ChevronLeft, ChevronRight, LoaderCircle } from '@lucide/svelte';
  import Alert from '$components/Alert.svelte';
  import * as Card from '$lib/components/ui/card';
  import * as Table from '$lib/components/ui/table';
  import { Button } from '$lib/components/ui/button';
  import { listTransactions, type Transaction } from '$lib/api/transactions';
  import { listCategories, type Category } from '$lib/api/categories';
  import { formatMoney } from '$lib/money';
  import { formatDate } from '$lib/dates';

  const LIMIT = 20;

  let items = $state<Transaction[]>([]);
  let total = $state(0);
  let offset = $state(0);
  let categories = $state<Category[]>([]);
  let loading = $state(true);
  let error = $state('');

  const categoryNames = $derived(
    new Map(categories.map((c) => [c.id, c.name])),
  );
  const from = $derived(total === 0 ? 0 : offset + 1);
  const to = $derived(offset + items.length);
  const hasPrev = $derived(offset > 0);
  const hasNext = $derived(offset + LIMIT < total);

  let lastRequest = 0;

  async function loadPage() {
    const id = ++lastRequest;
    loading = true;
    error = '';
    try {
      const page = await listTransactions({ limit: LIMIT, offset });
      if (id !== lastRequest) return;
      items = page.items;
      total = page.total;
    } catch {
      if (id !== lastRequest) return;
      error = 'Не удалось загрузить операции';
    } finally {
      if (id === lastRequest) loading = false;
    }
  }

  async function loadCategories() {
    try {
      categories = await listCategories();
    } catch {
      // без категорий в таблице будут прочерки, список операций это не ломает
    }
  }

  function next() {
    offset += LIMIT;
    loadPage();
  }

  function prev() {
    offset = Math.max(0, offset - LIMIT);
    loadPage();
  }

  onMount(() => {
    loadCategories();
    loadPage();
  });
</script>

<Card.Root>
  <Card.Header>
    <Card.Title>Операции</Card.Title>
  </Card.Header>
  <Card.Content class="grid gap-4">
    <Alert message={error} />

    {#if loading}
      <LoaderCircle class="text-primary size-5 animate-spin" />
    {:else if items.length === 0 && !error}
      <p class="text-muted-foreground">Операций пока нет</p>
    {:else if items.length > 0}
      <Table.Root>
        <Table.Header>
          <Table.Row>
            <Table.Head>Дата</Table.Head>
            <Table.Head>Категория</Table.Head>
            <Table.Head>Комментарий</Table.Head>
            <Table.Head class="text-right">Сумма</Table.Head>
          </Table.Row>
        </Table.Header>
        <Table.Body>
          {#each items as t (t.id)}
            <Table.Row>
              <Table.Cell class="whitespace-nowrap">
                {formatDate(t.date)}
              </Table.Cell>
              <Table.Cell>{categoryNames.get(t.category_id) ?? '—'}</Table.Cell>
              <Table.Cell>{t.comment ?? ''}</Table.Cell>
              <Table.Cell class="text-right whitespace-nowrap tabular-nums">
                {#if t.type === 'expense'}
                  <span class="text-destructive">−{formatMoney(t.amount)}</span>
                {:else}
                  <span class="text-green-600">+{formatMoney(t.amount)}</span>
                {/if}
              </Table.Cell>
            </Table.Row>
          {/each}
        </Table.Body>
      </Table.Root>
    {/if}

    {#if total > 0 && !error}
      <div class="flex items-center justify-between">
        <span class="text-muted-foreground text-sm">
          {from}–{to} из {total}
        </span>
        <div class="flex gap-2">
          <Button
            variant="outline"
            size="sm"
            onclick={prev}
            disabled={!hasPrev || loading}
          >
            <ChevronLeft class="size-4" />
            Назад
          </Button>
          <Button
            variant="outline"
            size="sm"
            onclick={next}
            disabled={!hasNext || loading}
          >
            Вперёд
            <ChevronRight class="size-4" />
          </Button>
        </div>
      </div>
    {/if}
  </Card.Content>
</Card.Root>
