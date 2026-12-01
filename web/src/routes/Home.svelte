<script lang="ts">
  import { onMount } from 'svelte';
  import {
    ArrowDownLeft,
    ArrowUpRight,
    Gauge,
    History,
    TrendingDown,
    TrendingUp,
    Wallet,
  } from '@lucide/svelte';
  import Alert from '$components/Alert.svelte';
  import LimitMeter from '$components/LimitMeter.svelte';
  import { Button } from '$lib/components/ui/button';
  import * as Card from '$lib/components/ui/card';
  import { getCurrentUsage, type LimitUsage } from '$lib/api/limits';
  import { getCategoriesReport } from '$lib/api/reports';
  import { listTransactions, type Transaction } from '$lib/api/transactions';
  import { listCategories, type Category } from '$lib/api/categories';
  import { formatMoney, fromCents, toCents } from '$lib/money';
  import {
    dayEndToApi,
    dayStartToApi,
    formatDate,
    formatMonth,
    monthStartDate,
    todayDate,
  } from '$lib/dates';
  import { Skeleton } from '$lib/components/ui/skeleton';
  import CountUp from '$components/CountUp.svelte';

  let usage = $state<LimitUsage | null>(null);
  let expense = $state<string | null>(null);
  let income = $state<string | null>(null);
  let recent = $state<Transaction[]>([]);
  let categories = $state<Category[]>([]);
  let loading = $state(true);
  let error = $state('');

  const categoryNames = $derived(
    new Map(categories.map((c) => [c.id, c.name])),
  );
  const balance = $derived(
    income !== null && expense !== null
      ? fromCents(toCents(income) - toCents(expense))
      : null,
  );
  const balanceNegative = $derived(!!balance?.startsWith('-'));

  onMount(async () => {
    const period = {
      date_from: dayStartToApi(monthStartDate()),
      date_to: dayEndToApi(todayDate()),
    };

    // карточки независимы: упавший запрос не должен прятать остальные
    const results = await Promise.allSettled([
      getCurrentUsage(),
      getCategoriesReport({ ...period, type: 'expense' }),
      getCategoriesReport({ ...period, type: 'income' }),
      listTransactions({ limit: 5 }),
      listCategories(),
    ]);

    if (results[0].status === 'fulfilled') usage = results[0].value;
    if (results[1].status === 'fulfilled') expense = results[1].value.total;
    if (results[2].status === 'fulfilled') income = results[2].value.total;
    if (results[3].status === 'fulfilled') recent = results[3].value.items;
    if (results[4].status === 'fulfilled') categories = results[4].value;

    if (results.some((r) => r.status === 'rejected')) {
      error = 'Часть данных не удалось загрузить';
    }
    loading = false;
  });
</script>

{#snippet stat(
  label: string,
  value: string | null,
  tone: string,
  Icon: typeof Wallet,
  iconTone: string,
)}
  <Card.Root class="gap-0 py-4">
    <Card.Content class="flex flex-row items-center gap-3 px-4">
      <div
        class="flex size-9 shrink-0 items-center justify-center rounded-full {iconTone}"
      >
        <Icon class="size-4" aria-hidden="true" />
      </div>
      <div class="min-w-0">
        <p class="text-muted-foreground text-xs">{label}</p>
        <p
          class="truncate text-lg font-semibold tabular-nums sm:text-xl {tone}"
        >
          {#if value === null}—{:else}<CountUp {value} />{/if}
        </p>
      </div>
    </Card.Content>
  </Card.Root>
{/snippet}

<div class="grid gap-4">
  <h1 class="text-2xl font-semibold">
    Обзор&nbsp;<span class="text-muted-foreground font-normal">
      · {formatMonth(monthStartDate())}
    </span>
  </h1>

  <Alert message={error} kind="warning" />

  {#if loading}
    <div role="status" aria-label="Загрузка" class="grid gap-4">
      <div class="grid gap-3 sm:grid-cols-3">
        <Skeleton class="h-[74px] rounded-xl" />
        <Skeleton class="h-[74px] rounded-xl" />
        <Skeleton class="h-[74px] rounded-xl" />
      </div>
      <Skeleton class="h-48 rounded-xl" />
      <Skeleton class="h-64 rounded-xl" />
    </div>
  {:else}
    <div class="grid gap-3 sm:grid-cols-3">
      <div class="rise">
        {@render stat(
          'Доходы',
          income,
          'text-success',
          TrendingUp,
          'bg-success/10 text-success',
        )}
      </div>
      <div class="rise [animation-delay:70ms]">
        {@render stat(
          'Расходы',
          expense,
          'text-destructive',
          TrendingDown,
          'bg-destructive/10 text-destructive',
        )}
      </div>
      <div class="rise [animation-delay:140ms]">
        {@render stat(
          'Баланс',
          balance,
          balanceNegative ? 'text-destructive' : '',
          Wallet,
          balanceNegative
            ? 'bg-destructive/10 text-destructive'
            : 'bg-primary/10 text-primary',
        )}
      </div>
    </div>

    {#if usage}
      <Card.Root class="rise [animation-delay:210ms]">
        <Card.Header>
          <Card.Title class="flex items-center gap-2">
            <Gauge class="text-primary size-5" aria-hidden="true" />
            Лимит на месяц
          </Card.Title>
        </Card.Header>
        <Card.Content class="grid gap-4">
          <LimitMeter {usage} />
          {#if usage.limit === null}
            <div>
              <Button size="sm" href="/limit">Задать лимит</Button>
            </div>
          {/if}
        </Card.Content>
      </Card.Root>
    {/if}

    <Card.Root class="rise [animation-delay:280ms]">
      <Card.Header>
        <Card.Title class="flex items-center gap-2">
          <History class="text-primary size-5" aria-hidden="true" />
          Последние операции
        </Card.Title>
        <Card.Action>
          <Button variant="ghost" size="sm" href="/transactions">Все</Button>
        </Card.Action>
      </Card.Header>
      <Card.Content>
        {#if recent.length === 0}
          <div class="grid justify-items-start gap-3">
            <p class="text-muted-foreground">Операций пока нет</p>
            <Button size="sm" href="/transactions">Добавить первую</Button>
          </div>
        {:else}
          <ul class="divide-y">
            {#each recent as t (t.id)}
              <li class="flex items-center justify-between gap-3 py-3">
                <div class="flex min-w-0 items-center gap-3">
                  <div
                    class="flex size-9 shrink-0 items-center justify-center rounded-full {t.type ===
                    'expense'
                      ? 'bg-destructive/10 text-destructive'
                      : 'bg-success/10 text-success'}"
                  >
                    {#if t.type === 'expense'}
                      <ArrowUpRight class="size-4" aria-hidden="true" />
                    {:else}
                      <ArrowDownLeft class="size-4" aria-hidden="true" />
                    {/if}
                  </div>
                  <div class="min-w-0">
                    <p class="truncate font-medium">
                      {categoryNames.get(t.category_id) ?? '—'}
                    </p>
                    <p class="text-muted-foreground truncate text-sm">
                      {formatDate(t.date)}{t.comment ? ` · ${t.comment}` : ''}
                    </p>
                  </div>
                </div>
                <span class="whitespace-nowrap tabular-nums">
                  {#if t.type === 'expense'}
                    <span class="text-destructive">
                      −{formatMoney(t.amount)}
                    </span>
                  {:else}
                    <span class="text-success">+{formatMoney(t.amount)}</span>
                  {/if}
                </span>
              </li>
            {/each}
          </ul>
        {/if}
      </Card.Content>
    </Card.Root>
  {/if}
</div>
