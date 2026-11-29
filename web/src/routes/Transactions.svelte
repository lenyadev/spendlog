<script lang="ts">
  import { onMount } from 'svelte';
  import Alert from '../components/Alert.svelte';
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

<div class="card bg-base-100 shadow-sm">
  <div class="card-body">
    <div class="flex items-baseline justify-between">
      <h2 class="card-title">Операции</h2>
      {#if !loading && !error}
        <span class="text-base-content/60 text-sm">Всего: {total}</span>
      {/if}
    </div>
    <Alert message={error} />

    {#if loading}
      <span class="loading loading-spinner text-primary"></span>
    {:else if items.length === 0 && !error}
      <p class="text-base-content/60">Операций пока нет</p>
    {:else if items.length > 0}
      <div class="overflow-x-auto">
        <table class="table">
          <thead>
            <tr>
              <th>Дата</th>
              <th>Категория</th>
              <th>Комментарий</th>
              <th class="text-right">Сумма</th>
            </tr>
          </thead>
          <tbody>
            {#each items as t (t.id)}
              <tr>
                <td class="whitespace-nowrap">{formatDate(t.date)}</td>
                <td>{categoryNames.get(t.category_id) ?? '—'}</td>
                <td>{t.comment ?? ''}</td>
                <td class="text-right whitespace-nowrap tabular-nums">
                  {#if t.type === 'expense'}
                    <span class="text-error">−{formatMoney(t.amount)}</span>
                  {:else}
                    <span class="text-success">+{formatMoney(t.amount)}</span>
                  {/if}
                </td>
              </tr>
            {/each}
          </tbody>
        </table>
      </div>
    {/if}
  </div>
</div>
