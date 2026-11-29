<script lang="ts">
  import { onMount } from 'svelte';
  import { LoaderCircle } from '@lucide/svelte';
  import Alert from '$components/Alert.svelte';
  import LimitForm from '$components/LimitForm.svelte';
  import * as Card from '$lib/components/ui/card';
  import {
    getCurrentUsage,
    createLimit,
    updateLimit,
    type LimitUsage,
  } from '$lib/api/limits';
  import { formatMoney } from '$lib/money';
  import { formatMonth } from '$lib/dates';

  let usage = $state<LimitUsage | null>(null);
  let loading = $state(true);
  let error = $state('');

  async function load() {
    loading = true;
    error = '';
    try {
      usage = await getCurrentUsage();
    } catch {
      error = 'Не удалось загрузить лимит';
    } finally {
      loading = false;
    }
  }

  onMount(load);

  async function save(amount: string) {
    if (!usage) return;
    const input = { month: usage.month, amount };
    if (usage.limit === null) {
      await createLimit(input);
    } else {
      await updateLimit(input);
    }
    // обновляем цифры без спиннера, чтобы форма не пропадала
    try {
      usage = await getCurrentUsage();
    } catch {
      error = 'Лимит сохранён, но не удалось обновить данные';
    }
  }

  const hasLimit = $derived(usage !== null && usage.limit !== null);
  // процент нужен только для полосы и порогов, это не деньги
  const percent = $derived(
    usage?.percent_used ? Number(usage.percent_used) : 0,
  );
  const barWidth = $derived(Math.min(100, Math.max(0, percent)));
  const overspent = $derived(!!usage?.remaining?.startsWith('-'));
  const status = $derived<'ok' | 'warn' | 'over'>(
    overspent ? 'over' : percent >= 80 ? 'warn' : 'ok',
  );

  const barColor = {
    ok: 'bg-primary',
    warn: 'bg-yellow-500',
    over: 'bg-destructive',
  };
  const remainingColor = {
    ok: '',
    warn: 'text-yellow-600',
    over: 'text-destructive',
  };

  const message = $derived.by(() => {
    if (!usage || !hasLimit || usage.remaining === null) return '';
    if (status === 'over') {
      return `Лимит превышен на ${formatMoney(usage.remaining.slice(1))}`;
    }
    if (status === 'warn') {
      return `Лимит почти исчерпан, осталось ${formatMoney(usage.remaining)}`;
    }
    return `Вы в рамках бюджета, осталось ${formatMoney(usage.remaining)}`;
  });
  const messageKind = $derived(
    status === 'over' ? 'error' : status === 'warn' ? 'warning' : 'success',
  );
</script>

<div class="grid gap-4">
  <Card.Root>
    <Card.Header>
      <Card.Title>
        Лимит{usage ? `: ${formatMonth(usage.month)}` : ''}
      </Card.Title>
    </Card.Header>
    <Card.Content class="grid gap-6">
      <Alert message={error} />

      {#if loading}
        <LoaderCircle class="text-primary size-5 animate-spin" />
      {:else if usage}
        <div class="grid gap-4 sm:grid-cols-3">
          <div>
            <p class="text-muted-foreground text-sm">Потрачено</p>
            <p class="text-2xl font-semibold tabular-nums">
              {formatMoney(usage.spent)}
            </p>
          </div>
          <div>
            <p class="text-muted-foreground text-sm">Остаток</p>
            <p
              class="text-2xl font-semibold tabular-nums {remainingColor[
                status
              ]}"
            >
              {usage.remaining === null ? '—' : formatMoney(usage.remaining)}
            </p>
          </div>
          <div>
            <p class="text-muted-foreground text-sm">Лимит</p>
            <p class="text-2xl font-semibold tabular-nums">
              {usage.limit === null ? '—' : formatMoney(usage.limit)}
            </p>
          </div>
        </div>

        {#if hasLimit}
          <div class="grid gap-2">
            <div
              class="bg-muted h-3 w-full overflow-hidden rounded-full"
              role="progressbar"
              aria-valuemin="0"
              aria-valuemax="100"
              aria-valuenow={Math.round(barWidth)}
              aria-label="Использовано от лимита"
            >
              <div
                class="h-full rounded-full transition-all {barColor[status]}"
                style="width: {barWidth}%"
              ></div>
            </div>
            <p class="text-muted-foreground text-sm">
              Использовано {usage.percent_used}%
            </p>
          </div>
          <Alert {message} kind={messageKind} />
        {:else}
          <p class="text-muted-foreground">
            На этот месяц лимит не задан. Задайте его ниже, чтобы видеть остаток
            и процент.
          </p>
        {/if}
      {/if}
    </Card.Content>
  </Card.Root>

  {#if usage}
    <Card.Root>
      <Card.Header>
        <Card.Title>
          {hasLimit ? 'Изменить лимит' : 'Установить лимит'}
        </Card.Title>
      </Card.Header>
      <Card.Content>
        <LimitForm current={usage.limit} onsubmit={save} />
      </Card.Content>
    </Card.Root>
  {/if}
</div>
