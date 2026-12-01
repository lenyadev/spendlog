<script lang="ts">
  import { onMount } from 'svelte';
  import { toast } from 'svelte-sonner';
  import {
    ChevronLeft,
    ChevronRight,
    Pencil,
    Plus,
    Trash2,
    ReceiptText,
    SearchX,
  } from '@lucide/svelte';
  import Alert from '$components/Alert.svelte';
  import ConfirmDialog from '$components/ConfirmDialog.svelte';
  import TransactionForm from '$components/TransactionForm.svelte';
  import * as Card from '$lib/components/ui/card';
  import * as Dialog from '$lib/components/ui/dialog';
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
  import { selectClass } from '$lib/ui';
  import { navigate, route } from '../router';
  import EmptyState from '$components/EmptyState.svelte';
  import ListSkeleton from '$components/ListSkeleton.svelte';
  import PeriodPresets from '$components/PeriodPresets.svelte';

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

  // окно формы: создание (editing = null) или правка
  let formOpen = $state(false);
  let editing = $state<Transaction | null>(null);

  // окно подтверждения удаления
  let deleteOpen = $state(false);
  let deleting = $state<Transaction | null>(null);
  let deleteError = $state('');
  let removing = $state(false);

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

  function openCreate() {
    editing = null;
    formOpen = true;
  }

  function startEdit(transaction: Transaction) {
    editing = transaction;
    formOpen = true;
  }

  async function create(input: TransactionInput) {
    await createTransaction(input);
    formOpen = false;
    toast.success('Операция добавлена');
    await load(currentFilters);
  }

  async function update(input: TransactionInput) {
    const target = editing;
    if (!target) return;
    await updateTransaction(target.id, input);
    formOpen = false;
    toast.success('Операция сохранена');
    await load(currentFilters);
  }

  function askDelete(transaction: Transaction) {
    deleting = transaction;
    deleteError = '';
    deleteOpen = true;
  }

  async function confirmDelete() {
    const target = deleting;
    if (!target) return;
    deleteError = '';
    removing = true;
    try {
      try {
        await deleteTransaction(target.id);
      } catch (e) {
        // уже удалена в другой вкладке: для списка это то же самое
        if (!(e instanceof ApiError && e.status === 404)) throw e;
      }
      deleteOpen = false;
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
      <Button size="sm" onclick={openCreate}>
        <Plus class="size-4" aria-hidden="true" />
        Добавить
      </Button>
    </Card.Action>
  </Card.Header>
  <Card.Content class="grid gap-4">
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
    <PeriodPresets
      from={dateFrom}
      to={dateTo}
      onselect={(range) =>
        setQuery({ date_from: range.from, date_to: range.to })}
    />
    {#if hasFilters}
      <div>
        <Button variant="ghost" size="sm" onclick={resetFilters}>
          Сбросить фильтры
        </Button>
      </div>
    {/if}

    <Alert message={error} />

    {#if loading}
      <ListSkeleton rows={6} />
    {:else if items.length === 0 && !error}
      {#if hasFilters}
        <EmptyState
          icon={SearchX}
          title="По фильтрам ничего не найдено"
          description="Попробуйте изменить или сбросить фильтры"
        >
          <Button variant="outline" size="sm" onclick={resetFilters}>
            Сбросить фильтры
          </Button>
        </EmptyState>
      {:else}
        <EmptyState
          icon={ReceiptText}
          title="Операций пока нет"
          description="Добавьте первую, чтобы начать вести учёт"
        >
          <Button size="sm" onclick={openCreate}>Добавить операцию</Button>
        </EmptyState>
      {/if}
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
            <Table.Row class="motion-safe:animate-in motion-safe:fade-in">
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
                  <span class="text-success">+{formatMoney(t.amount)}</span>
                {/if}
              </Table.Cell>
              <Table.Cell class="text-right whitespace-nowrap">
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

<Dialog.Root bind:open={formOpen}>
  <Dialog.Content class="max-h-[90vh] overflow-y-auto sm:max-w-lg">
    <Dialog.Header>
      <Dialog.Title>
        {editing ? 'Редактирование операции' : 'Новая операция'}
      </Dialog.Title>
    </Dialog.Header>
    <TransactionForm
      {categories}
      initial={editing ?? undefined}
      submitLabel={editing ? 'Сохранить' : 'Добавить'}
      onsubmit={editing ? update : create}
      oncancel={() => (formOpen = false)}
    />
  </Dialog.Content>
</Dialog.Root>

<ConfirmDialog
  bind:open={deleteOpen}
  title="Удалить операцию?"
  description="Это действие нельзя отменить."
  busy={removing}
  error={deleteError}
  onconfirm={confirmDelete}
/>
