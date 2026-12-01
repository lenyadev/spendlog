<script lang="ts">
  import Alert from './Alert.svelte';
  import type { LimitUsage } from '$lib/api/limits';
  import { formatMoney } from '$lib/money';

  type Props = { usage: LimitUsage };
  let { usage }: Props = $props();

  const hasLimit = $derived(usage.limit !== null);
  // процент нужен только для полосы и порогов, это не деньги
  const percent = $derived(usage.percent_used ? Number(usage.percent_used) : 0);
  const barWidth = $derived(Math.min(100, Math.max(0, percent)));
  const overspent = $derived(!!usage.remaining?.startsWith('-'));
  const status = $derived<'ok' | 'warn' | 'over'>(
    overspent ? 'over' : percent >= 80 ? 'warn' : 'ok',
  );

  const barColor = {
    ok: 'bg-primary',
    warn: 'bg-warning',
    over: 'bg-destructive',
  };
  const remainingColor = {
    ok: '',
    warn: 'text-warning',
    over: 'text-destructive',
  };

  const message = $derived.by(() => {
    if (!hasLimit || usage.remaining === null) return '';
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

<div class="grid gap-6">
  <div class="grid gap-4 sm:grid-cols-3">
    <div>
      <p class="text-muted-foreground text-sm">Потрачено</p>
      <p class="text-2xl font-semibold tabular-nums">
        {formatMoney(usage.spent)}
      </p>
    </div>
    <div>
      <p class="text-muted-foreground text-sm">Остаток</p>
      <p class="text-2xl font-semibold tabular-nums {remainingColor[status]}">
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
          class="bar-grow h-full rounded-full transition-all {barColor[status]}"
          style="width: {barWidth}%"
        ></div>
      </div>
      <p class="text-muted-foreground text-sm">
        Использовано {usage.percent_used?.replace('.', ',')}%
      </p>
    </div>
    <Alert {message} kind={messageKind} />
  {:else}
    <p class="text-muted-foreground">На этот месяц лимит не задан.</p>
  {/if}
</div>
