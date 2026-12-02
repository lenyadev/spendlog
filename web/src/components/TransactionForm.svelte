<script lang="ts">
  import { onMount, untrack } from 'svelte';
  import Alert from './Alert.svelte';
  import FieldError from './FieldError.svelte';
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
  import { normalizeAmount, NBSP, CURRENCY_SYMBOL } from '$lib/money';
  import { fromApiDate, nowLocalInput, toApiDate } from '$lib/dates';
  import { selectClass } from '$lib/ui';
  import { readLastCategory, saveLastCategory } from '$lib/lastCategory';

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

  // для новой операции подставляем прошлую категорию, если она ещё существует
  function initialCategory(): string {
    const saved = readLastCategory();
    return categories.some((c) => String(c.id) === saved) ? saved : '';
  }

  // начальные значения берём один раз, форма потом живёт своей жизнью
  const start = untrack(() => initial);

  let type = $state<TransactionType>(start?.type ?? 'expense');
  let amount = $state(start?.amount ?? '');
  let date = $state(start ? fromApiDate(start.date) : nowLocalInput());
  let categoryId = $state(
    start ? String(start.category_id) : untrack(initialCategory),
  );
  let comment = $state(start?.comment ?? '');

  let fieldErrors = $state<Record<string, string>>({});
  let formError = $state('');
  let busy = $state(false);

  // форма открылась: фокус на первое поле, чтобы не искать её Tab-ом
  let amountInput = $state<HTMLInputElement | null>(null);
  onMount(() => amountInput?.focus());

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
      if (!start) saveLastCategory(categoryId);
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

<!-- svelte-ignore a11y_no_noninteractive_element_interactions -->
<form
  class="grid gap-4"
  onsubmit={handleSubmit}
  onkeydown={(e) => e.key === 'Escape' && oncancel?.()}
>
  <Alert message={formError} />

  {#if categories.length === 0}
    <p class="text-muted-foreground text-sm">
      Сначала создайте категорию на странице
      <a href="/categories" class="text-primary hover:underline">Категории</a>.
    </p>
  {/if}

  <div class="grid grid-cols-2 gap-2" role="group" aria-label="Тип операции">
    <Button
      type="button"
      variant={type === 'expense' ? 'default' : 'outline'}
      aria-pressed={type === 'expense'}
      onclick={() => (type = 'expense')}
    >
      Расход
    </Button>
    <Button
      type="button"
      variant={type === 'income' ? 'default' : 'outline'}
      aria-pressed={type === 'income'}
      onclick={() => (type = 'income')}
    >
      Доход
    </Button>
  </div>
  <FieldError id="tx-type-error" message={fieldErrors.type} />

  <div class="grid gap-4 sm:grid-cols-2">
    <div class="grid gap-1.5">
      <Label for="tx-amount">Сумма,{NBSP}{CURRENCY_SYMBOL}</Label>
      <Input
        id="tx-amount"
        inputmode="decimal"
        placeholder="0,00"
        autocomplete="off"
        aria-invalid={!!fieldErrors.amount}
        aria-describedby={fieldErrors.amount ? 'tx-amount-error' : undefined}
        bind:ref={amountInput}
        bind:value={amount}
      />
      <FieldError id="tx-amount-error" message={fieldErrors.amount} />
    </div>

    <div class="grid gap-1.5">
      <Label for="tx-category">Категория</Label>
      <select
        id="tx-category"
        class={selectClass}
        aria-invalid={!!fieldErrors.category_id}
        aria-describedby={fieldErrors.category_id
          ? 'tx-category-error'
          : undefined}
        bind:value={categoryId}
      >
        <option value="">Выберите...</option>
        {#each categories as c (c.id)}
          <option value={String(c.id)}>{c.name}</option>
        {/each}
      </select>
      <FieldError id="tx-category-error" message={fieldErrors.category_id} />
    </div>
  </div>

  <div class="grid gap-1.5">
    <Label for="tx-date">Дата и время</Label>
    <Input
      id="tx-date"
      type="datetime-local"
      aria-invalid={!!fieldErrors.date}
      aria-describedby={fieldErrors.date ? 'tx-date-error' : undefined}
      bind:value={date}
    />
    <FieldError id="tx-date-error" message={fieldErrors.date} />
  </div>

  <div class="grid gap-1.5">
    <Label for="tx-comment">Комментарий</Label>
    <Input
      id="tx-comment"
      autocomplete="off"
      aria-invalid={!!fieldErrors.comment}
      aria-describedby={fieldErrors.comment ? 'tx-comment-error' : undefined}
      bind:value={comment}
    />
    <FieldError id="tx-comment-error" message={fieldErrors.comment} />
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
