<script lang="ts">
  import { onMount } from 'svelte';
  import { ChevronLeft, ChevronRight, Pencil, Trash2 } from '@lucide/svelte';
  import Alert from '$components/Alert.svelte';
  import TransactionForm from '$components/TransactionForm.svelte';
  import * as Card from '$lib/components/ui/card';
  import * as Table from '$lib/components/ui/table';
  import { Button } from '$lib/components/ui/button';
  import { Input } from '$lib/components/ui/input';
  import {
    listTransactions,
    createTransaction,
    updateTransaction,
    deleteTransaction,
    type Transaction,
    type TransactionFilters,
    type TransactionInput,
  } from '$lib/api/transactions';
  import { listCategories, type Category } from '$lib/api/categories';
  import { ApiError } from '$lib/api/errors';
  import { formatMoney } from '$lib/money';
  import { formatDate, dayStartToApi, dayEndToApi } from '$lib/dates';
  import { navigate, route } from '../router';
  import { selectClass } from '$lib/ui';
  import Spinner from '$components/Spinner.svelte';
  import { toast } from 'svelte-sonner';

  const LIMIT = 20;
  // фильтры живут в адресе страницы
  const search = $derived(route.search as Record<string, unknown>);

  function param(key: string): string {
    const value = search[key];
    return value === undefined || value === null ? '' : String(value);
  }

  const typeParam = $derived(param('type'));
  const typeFilter = $derived(
    typeParam === 'expense' || typeParam === 'income' ? typeParam : '',
  );
  const categoryFilter = $derived(param('category_id'));
  const dateFrom = $derived(param('date_from'));
  const dateTo = $derived(param('date_to'));
  const offset = $derived(Number(param('offset')) || 0);
  const hasFilters = $derived(
    !!(typeFilter || categoryFilter || dateFrom || dateTo),
  );

  const currentFilters = $derived<TransactionFilters>({
    type: typeFilter || undefined,
    category_id: categoryFilter ? Number(categoryFilter) : undefined,
    date_from: dateFrom ? dayStartToApi(dateFrom) : undefined,
    date_to: dateTo ? dayEndToApi(dateTo) : undefined,
    limit: LIMIT,
    offset,
  });

  function setQuery(changes: Record<string, string>, keepOffset = false) {
    const current = Object.fromEntries(
      Object.keys(search).map((key) => [key, param(key)]),
    );
    const merged: Record<string, string> = { ...current, ...changes };
    if (!keepOffset) delete merged.offset;

    const entries = Object.entries(merged).filter(([, value]) => value);
    navigate('/transactions', {
      search: new URLSearchParams(entries).toString(),
    });
  }

  function resetFilters() {
    navigate('/transactions');
  }

  let items = $state<Transaction[]>([]);
  let total = $state(0);
  let categories = $state<Category[]>([]);
  let loading = $state(true);
  let error = $state('');

  // в один момент открыта одна форма: создание или правка
  let showForm = $state(false);
  let editing = $state<Transaction | null>(null);

  // удаление: id строки в режиме подтверждения
  let deletingId = $state<number | null>(null);
  let removing = $state(false);
  let deleteError = $state('');

  const categoryNames = $derived(
    new Map(categories.map((c) => [c.id, c.name])),
  );
  const from = $derived(total === 0 ? 0 : offset + 1);
  const to = $derived(offset + items.length);
  const hasPrev = $derived(offset > 0);
  const hasNext = $derived(offset + LIMIT < total);

  let lastRequest = 0;

  async function load(filters: TransactionFilters) {
    const id = ++lastRequest;
    loading = true;
    error = '';
    try {
      const page = await listTransactions(filters);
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

  // любое изменение адреса перезагружает список
  $effect(() => {
    load(currentFilters);
  });

  onMount(async () => {
    try {
      categories = await listCategories();
    } catch {
      // без категорий в таблице будут прочерки, список операций это не ломает
    }
  });

  function toggleCreate() {
    editing = null;
    showForm = !showForm;
  }

  function startEdit(transaction: Transaction) {
    showForm = false;
    deletingId = null;
    editing = transaction;
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  async function create(input: TransactionInput) {
    await createTransaction(input);
    showForm = false;
    toast.success('Операция добавлена');
    await load(currentFilters);
  }

  async function update(input: TransactionInput) {
    const target = editing;
    if (!target) return;
    await updateTransaction(target.id, input);
    editing = null;
    toast.success('Операция сохранена');
    await load(currentFilters);
  }

  function askDelete(transaction: Transaction) {
    deletingId = transaction.id;
    deleteError = '';
  }

  function cancelDelete() {
    deletingId = null;
  }

  async function confirmDelete() {
    if (deletingId === null) return;
    const id = deletingId;
    deleteError = '';
    removing = true;
    try {
      try {
        await deleteTransaction(id);
      } catch (e) {
        // уже удалена в другой вкладке: для списка это то же самое
        if (!(e instanceof ApiError && e.status === 404)) throw e;
      }
      deletingId = null;
      if (editing?.id === id) editing = null;
      toast.success('Операция удалена');

      if (items.length === 1 && offset > 0) {
        prev(); // последняя запись страницы: уходим назад, список перезагрузится сам
      } else {
        await load(currentFilters);
      }
    } catch {
      deleteError = 'Не удалось удалить операцию';
    } finally {
      removing = false;
    }
  }

  function next() {
    setQuery({ offset: String(offset + LIMIT) }, true);
  }

  function prev() {
    const value = Math.max(0, offset - LIMIT);
    setQuery({ offset: value > 0 ? String(value) : '' }, true);
  }
</script>

<Card.Root>
  <Card.Header>
    <Card.Title>Операции</Card.Title>
    <Card.Action>
      <Button size="sm" onclick={toggleCreate}>
        {showForm ? 'Закрыть' : 'Добавить'}
      </Button>
    </Card.Action>
  </Card.Header>
  <Card.Content class="grid gap-4">
    {#if editing}
      {#key editing.id}
        <div class="rounded-lg border p-4">
          <h3 class="mb-3 font-medium">Редактирование операции</h3>
          <TransactionForm
            {categories}
            initial={editing}
            submitLabel="Сохранить"
            onsubmit={update}
            oncancel={() => (editing = null)}
          />
        </div>
      {/key}
    {:else if showForm}
      <div class="rounded-lg border p-4">
        <TransactionForm
          {categories}
          submitLabel="Добавить"
          onsubmit={create}
          oncancel={() => (showForm = false)}
        />
      </div>
    {/if}

    <div class="grid grid-cols-2 gap-2 sm:grid-cols-4">
      <select
        class={selectClass}
        aria-label="Тип операции"
        value={typeFilter}
        onchange={(e) => setQuery({ type: e.currentTarget.value })}
      >
        <option value="">Все типы</option>
        <option value="expense">Расходы</option>
        <option value="income">Доходы</option>
      </select>

      <select
        class={selectClass}
        aria-label="Категория"
        value={categoryFilter}
        onchange={(e) => setQuery({ category_id: e.currentTarget.value })}
      >
        <option value="">Все категории</option>
        {#each categories as c (c.id)}
          <option value={String(c.id)}>{c.name}</option>
        {/each}
      </select>

      <Input
        type="date"
        aria-label="С даты"
        value={dateFrom}
        onchange={(e) => setQuery({ date_from: e.currentTarget.value })}
      />
      <Input
        type="date"
        aria-label="По дату"
        value={dateTo}
        onchange={(e) => setQuery({ date_to: e.currentTarget.value })}
      />
    </div>
    {#if hasFilters}
      <div>
        <Button variant="ghost" size="sm" onclick={resetFilters}>
          Сбросить фильтры
        </Button>
      </div>
    {/if}

    <Alert message={error} />
    <Alert message={deleteError} />

    {#if loading}
      <Spinner />
    {:else if items.length === 0 && !error}
      <p class="text-muted-foreground">
        {hasFilters ? 'По фильтрам ничего не найдено' : 'Операций пока нет'}
      </p>
    {:else if items.length > 0}
      <Table.Root>
        <Table.Header>
          <Table.Row>
            <Table.Head>Дата</Table.Head>
            <Table.Head>Категория</Table.Head>
            <Table.Head class="hidden sm:table-cell">Комментарий</Table.Head>
            <Table.Head class="text-right">Сумма</Table.Head>
            <Table.Head><span class="sr-only">Действия</span></Table.Head>
          </Table.Row>
        </Table.Header>
        <Table.Body>
          {#each items as t (t.id)}
            <Table.Row>
              <Table.Cell class="whitespace-nowrap">
                {formatDate(t.date)}
              </Table.Cell>
              <Table.Cell>
                {categoryNames.get(t.category_id) ?? '—'}
                {#if t.comment}
                  <span class="text-muted-foreground block text-xs sm:hidden">
                    {t.comment}
                  </span>
                {/if}
              </Table.Cell>
              <Table.Cell class="hidden sm:table-cell">
                {t.comment ?? ''}
              </Table.Cell>
              <Table.Cell class="text-right whitespace-nowrap tabular-nums">
                {#if t.type === 'expense'}
                  <span class="text-destructive">−{formatMoney(t.amount)}</span>
                {:else}
                  <span class="text-green-700">+{formatMoney(t.amount)}</span>
                {/if}
              </Table.Cell>
              <Table.Cell class="text-right whitespace-nowrap">
                {#if deletingId === t.id}
                  <span class="mr-1 text-sm">Удалить?</span>
                  <Button
                    variant="destructive"
                    size="sm"
                    onclick={confirmDelete}
                    disabled={removing}
                  >
                    Да
                  </Button>
                  <Button variant="ghost" size="sm" onclick={cancelDelete}>
                    Нет
                  </Button>
                {:else}
                  <Button
                    variant="ghost"
                    size="icon"
                    aria-label="Изменить"
                    onclick={() => startEdit(t)}
                  >
                    <Pencil class="size-4" />
                  </Button>
                  <Button
                    variant="ghost"
                    size="icon"
                    class="text-destructive"
                    aria-label="Удалить"
                    onclick={() => askDelete(t)}
                  >
                    <Trash2 class="size-4" />
                  </Button>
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
