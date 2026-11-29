<script lang="ts">
  import { untrack } from 'svelte';
  import Alert from './Alert.svelte';
  import { Button } from '$lib/components/ui/button';
  import { Input } from '$lib/components/ui/input';
  import { Label } from '$lib/components/ui/label';
  import { ApiError, ValidationError } from '$lib/api/errors';
  import FieldError from './FieldError.svelte';
  import { normalizeAmount } from '$lib/money';

  type Props = {
    current: string | null;
    onsubmit: (amount: string) => Promise<void>;
  };
  let { current, onsubmit }: Props = $props();

  // начальное значение берём один раз: дальше поле принадлежит пользователю
  let amount = $state(untrack(() => current ?? ''));
  let fieldError = $state('');
  let formError = $state('');
  let saved = $state(false);
  let busy = $state(false);

  async function handleSubmit(event: SubmitEvent) {
    event.preventDefault();
    formError = '';
    saved = false;

    const normalized = normalizeAmount(amount);
    if (normalized === null) {
      fieldError = 'Введите сумму, например 50000 или 50000,50';
      return;
    }
    fieldError = '';

    busy = true;
    try {
      await onsubmit(normalized);
      saved = true;
    } catch (e) {
      if (e instanceof ValidationError) {
        fieldError = e.fields.amount ?? 'Некорректная сумма';
      } else if (e instanceof ApiError && e.status === 409) {
        formError = 'Лимит на этот месяц уже задан. Обновите страницу';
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
  <Alert message={saved ? 'Лимит сохранён' : ''} kind="success" />

  <div class="grid gap-1.5">
    <Label for="limit-amount">Сумма лимита на месяц</Label>
    <div class="flex gap-2">
      <Input
        id="limit-amount"
        class="max-w-xs"
        inputmode="decimal"
        placeholder="0,00"
        autocomplete="off"
        aria-invalid={!!fieldError}
        bind:value={amount}
        oninput={() => (saved = false)}
      />
      <Button type="submit" disabled={busy}>
        {busy ? 'Сохранение...' : current === null ? 'Установить' : 'Изменить'}
      </Button>
    </div>
    <FieldError id="limit-amount-error" message={fieldError} />
  </div>
</form>
