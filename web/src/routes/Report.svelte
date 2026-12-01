<script lang="ts">
  import Alert from '$components/Alert.svelte';
  import * as Card from '$lib/components/ui/card';
  import * as Table from '$lib/components/ui/table';
  import { Input } from '$lib/components/ui/input';
  import { getCategoriesReport, type CategoryReport } from '$lib/api/reports';
  import type { TransactionType } from '$lib/api/transactions';
  import { formatMoney, formatShare, toCents } from '$lib/money';
  import {
    dayEndToApi,
    dayStartToApi,
    monthStartDate,
    todayDate,
  } from '$lib/dates';
  import { selectClass } from '$lib/ui';
  import { ChartColumn } from '@lucide/svelte';
  import EmptyState from '$components/EmptyState.svelte';
  import ListSkeleton from '$components/ListSkeleton.svelte';
  import PeriodPresets from '$components/PeriodPresets.svelte';

  let dateFrom = $state(monthStartDate());
  let dateTo = $state(todayDate());
  let type = $state<TransactionType>('expense');

  let report = $state<CategoryReport | null>(null);
  let loading = $state(true);
  let error = $state('');

  // строки "YYYY-MM-DD" сравниваются как текст: порядок совпадает с хронологическим
  const invalidPeriod = $derived(!dateFrom || !dateTo || dateFrom > dateTo);

  const rows = $derived(
    report
      ? [...report.items].sort((a, b) => {
          const x = toCents(a.total);
          const y = toCents(b.total);
          return x < y ? 1 : x > y ? -1 : 0;
        })
      : [],
  );

  let lastRequest = 0;

  async function load(from: string, to: string, kind: TransactionType) {
    const id = ++lastRequest;
    loading = true;
    error = '';
    try {
      const result = await getCategoriesReport({
        date_from: dayStartToApi(from),
        date_to: dayEndToApi(to),
        type: kind,
      });
      if (id !== lastRequest) return;
      report = result;
    } catch {
      if (id !== lastRequest) return;
      error = 'Не удалось загрузить отчёт';
    } finally {
      if (id === lastRequest) loading = false;
    }
  }

  // любое изменение периода или типа перезагружает отчёт
  $effect(() => {
    if (invalidPeriod) return;
    load(dateFrom, dateTo, type);
  });
</script>

<Card.Root>
  <Card.Header>
    <Card.Title>Отчёт по категориям</Card.Title>
  </Card.Header>
  <Card.Content class="grid gap-4">
    <div class="grid grid-cols-2 gap-2 sm:grid-cols-3">
      <Input type="date" aria-label="С даты" bind:value={dateFrom} />
      <Input type="date" aria-label="По дату" bind:value={dateTo} />
      <select class={selectClass} aria-label="Тип операций" bind:value={type}>
        <option value="expense">Расходы</option>
        <option value="income">Доходы</option>
      </select>
    </div>
    <PeriodPresets
      from={dateFrom}
      to={dateTo}
      onselect={(range) => {
        dateFrom = range.from;
        dateTo = range.to;
      }}
    />

    {#if invalidPeriod}
      <Alert
        message="Проверьте период: дата начала должна быть не позже даты конца"
        kind="warning"
      />
    {:else}
      <Alert message={error} />

      {#if loading}
        <ListSkeleton rows={5} />
      {:else if report && rows.length === 0}
        <EmptyState
          icon={ChartColumn}
          title="За выбранный период операций нет"
          description="Измените даты или тип операций"
        />
      {:else if report}
        <Table.Root>
          <Table.Header>
            <Table.Row>
              <Table.Head>Категория</Table.Head>
              <Table.Head>Доля</Table.Head>
              <Table.Head class="text-right">Сумма</Table.Head>
            </Table.Row>
          </Table.Header>
          <Table.Body>
            {#each rows as row (row.category_id)}
              {@const share = formatShare(row.total, report.total)}
              <Table.Row>
                <Table.Cell>{row.category_name}</Table.Cell>
                <Table.Cell>
                  <div class="flex items-center gap-2">
                    <div
                      class="bg-muted h-1.5 w-24 overflow-hidden rounded-full"
                    >
                      <div
                        class="bg-primary h-full rounded-full"
                        style="width: {Number(share)}%"
                      ></div>
                    </div>
                    <span class="text-muted-foreground text-sm tabular-nums">
                      {share.replace('.', ',')}%
                    </span>
                  </div>
                </Table.Cell>
                <Table.Cell class="text-right tabular-nums">
                  {formatMoney(row.total)}
                </Table.Cell>
              </Table.Row>
            {/each}
          </Table.Body>
          <Table.Footer>
            <Table.Row>
              <Table.Cell class="font-semibold">Итого</Table.Cell>
              <Table.Cell></Table.Cell>
              <Table.Cell class="text-right font-semibold tabular-nums">
                {formatMoney(report.total)}
              </Table.Cell>
            </Table.Row>
          </Table.Footer>
        </Table.Root>
      {/if}
    {/if}
  </Card.Content>
</Card.Root>
