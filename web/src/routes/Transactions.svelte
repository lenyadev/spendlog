<script lang="ts">
  import { onMount } from 'svelte';
  import { LoaderCircle } from '@lucide/svelte';
  import Alert from '../components/Alert.svelte';
  import * as Card from '$lib/components/ui/card';
  import * as Table from '$lib/components/ui/table';
  import { listTransactions, type Transaction } from '$lib/api/transactions';
  import { listCategories, type Category } from '$lib/api/categories';
  import { formatMoney } from '$lib/money';
  import { formatDate } from '$lib/dates';

  let items = $state<Transaction[]>([]);
  let total = $state(0);
  let categories = $state<Category[]>([]);
  let loading = $state(true);
  let error = $state('');

  const categoryNames = $derived(
    new Map(categories.map((c) => [c.id, c.name])),
  );

  async function load() {
    loading = true;
    error = '';
    try {
      const [page, cats] = await Promise.all([
        listTransactions({ limit: 20 }),
        listCategories(),
      ]);
      items = page.items;
      total = page.total;
      categories = cats;
    } catch {
      error = 'Не удалось загрузить операции';
    } finally {
      loading = false;
    }
  }

  onMount(load);
</script>

<Card.Root>
  <Card.Header class="flex flex-row items-baseline justify-between">
    <Card.Title>Операции</Card.Title>
    {#if !loading && !error}
      <span class="text-muted-foreground text-sm">Всего: {total}</span>
    {/if}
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
  </Card.Content>
</Card.Root>
