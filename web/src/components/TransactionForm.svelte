<script lang="ts">
  import { untrack } from 'svelte';
  import Alert from './Alert.svelte';
  import { Button } from '$lib/components/ui/button';
  import { Input } from '$lib/components/ui/input';
  import { Label } from '$lib/components/ui/label';
  import { ApiError, ValidationError } from '$lib/api/errors';
  import type { Category } from '$lib/api/categories';
  import type {
    Transaction,
    TransactionInput,
    TransactionType,
  } from '$lib/api/transactions';
  import { normalizeAmount } from '$lib/money';
  import { fromApiDate, nowLocalInput, toApiDate } from '$lib/dates';

  type Props = {
    categories: Category[];
    initial?: Transaction;
    submitLabel?: string;
    onsubmit: (input: TransactionInput) => Promise<void>;
    oncancel?: () => void;
  };

  let {
    categories,
    initial,
    submitLabel = 'Сохранить',
    onsubmit,
    oncancel,
  }: Props = $props();

  const selectClass =
    'border-input bg-background h-9 w-full rounded-md border px-3 text-sm shadow-xs outline-none focus-visible:ring-[3px] focus-visible:ring-ring/50';

  // начальные значения берём один раз, форма потом живёт своей жизнью
  const start = untrack(() => initial);

  let type = $state<TransactionType>(start?.type ?? 'expense');
  let amount = $state(start?.amount ?? '');
  let date = $state(start ? fromApiDate(start.date) : nowLocalInput());
  let categoryId = $state(start ? String(start.category_id) : '');
  let comment = $state(start?.comment ?? '');

  let fieldErrors = $state<Record<string, string>>({});
  let formError = $state('');
  let busy = $state(false);

  async function handleSubmit(event: SubmitEvent) {
    event.preventDefault();
    formError = '';

    const normalized = normalizeAmount(amount);
    const errors: Record<string, string> = {};
    if (normalized === null) {
      errors.amount = 'Введите сумму, например 150 или 150,50';
    }
    if (!date) errors.date = 'Укажите дату и время';
    if (!categoryId) errors.category_id = 'Выберите категорию';

    if (normalized === null || Object.keys(errors).length > 0) {
      fieldErrors = errors;
      return;
    }
    fieldErrors = {};

    busy = true;
    try {
      await onsubmit({
        type,
        amount: normalized,
        date: toApiDate(date),
        category_id: Number(categoryId),
        comment: comment.trim() || null,
      });
    } catch (e) {
      if (e instanceof ValidationError) {
        fieldErrors = e.fields;
      } else if (e instanceof ApiError) {
        formError = e.message;
      } else {
        formError = 'Бэкенд недоступен';
      }
    } finally {
      busy = false;
    }
  }
</script>

<form class="grid gap-4" onsubmit={handleSubmit}>
  <Alert message={formError} />

  {#if categories.length === 0}
    <p class="text-muted-foreground text-sm">
      Сначала создайте категорию на странице
      <a href="/categories" class="text-primary hover:underline">Категории</a>.
    </p>
  {/if}

  <div class="grid grid-cols-2 gap-2">
    <Button
      type="button"
      variant={type === 'expense' ? 'default' : 'outline'}
      onclick={() => (type = 'expense')}
    >
      Расход
    </Button>
    <Button
      type="button"
      variant={type === 'income' ? 'default' : 'outline'}
      onclick={() => (type = 'income')}
    >
      Доход
    </Button>
  </div>
  {#if fieldErrors.type}
    <p class="text-destructive text-sm">{fieldErrors.type}</p>
  {/if}

  <div class="grid gap-4 sm:grid-cols-2">
    <div class="grid gap-1.5">
      <Label for="tx-amount">Сумма</Label>
      <Input
        id="tx-amount"
        inputmode="decimal"
        placeholder="0,00"
        autocomplete="off"
        aria-invalid={!!fieldErrors.amount}
        bind:value={amount}
      />
      {#if fieldErrors.amount}
        <p class="text-destructive text-sm">{fieldErrors.amount}</p>
      {/if}
    </div>

    <div class="grid gap-1.5">
      <Label for="tx-category">Категория</Label>
      <select
        id="tx-category"
        class={selectClass}
        aria-invalid={!!fieldErrors.category_id}
        bind:value={categoryId}
      >
        <option value="">Выберите...</option>
        {#each categories as c (c.id)}
          <option value={String(c.id)}>{c.name}</option>
        {/each}
      </select>
      {#if fieldErrors.category_id}
        <p class="text-destructive text-sm">{fieldErrors.category_id}</p>
      {/if}
    </div>
  </div>

  <div class="grid gap-1.5">
    <Label for="tx-date">Дата и время</Label>
    <Input
      id="tx-date"
      type="datetime-local"
      aria-invalid={!!fieldErrors.date}
      bind:value={date}
    />
    {#if fieldErrors.date}
      <p class="text-destructive text-sm">{fieldErrors.date}</p>
    {/if}
  </div>

  <div class="grid gap-1.5">
    <Label for="tx-comment">Комментарий</Label>
    <Input
      id="tx-comment"
      autocomplete="off"
      aria-invalid={!!fieldErrors.comment}
      bind:value={comment}
    />
    {#if fieldErrors.comment}
      <p class="text-destructive text-sm">{fieldErrors.comment}</p>
    {/if}
  </div>

  <div class="flex gap-2">
    <Button type="submit" disabled={busy || categories.length === 0}>
      {busy ? 'Сохранение...' : submitLabel}
    </Button>
    {#if oncancel}
      <Button type="button" variant="ghost" onclick={oncancel}>Отмена</Button>
    {/if}
  </div>
</form>
