<script lang="ts">
  import { Button } from '$lib/components/ui/button';
  import { presetRange, type PeriodPreset } from '$lib/dates';

  type Range = { from: string; to: string };
  type Props = { from: string; to: string; onselect: (range: Range) => void };
  let { from, to, onselect }: Props = $props();

  const presets: { id: PeriodPreset; label: string }[] = [
    { id: 'today', label: 'Сегодня' },
    { id: 'week', label: '7 дней' },
    { id: 'month', label: 'Месяц' },
    { id: 'prev-month', label: 'Прошлый месяц' },
  ];

  // подсвечиваем кнопку, если выбранные даты совпадают с её периодом
  const active = $derived(
    presets.find((p) => {
      const range = presetRange(p.id);
      return range.from === from && range.to === to;
    })?.id,
  );
</script>

<div
  class="flex flex-wrap gap-2"
  role="group"
  aria-label="Быстрый выбор периода"
>
  {#each presets as p (p.id)}
    <Button
      type="button"
      size="sm"
      variant={active === p.id ? 'default' : 'outline'}
      aria-pressed={active === p.id}
      onclick={() => onselect(presetRange(p.id))}
    >
      {p.label}
    </Button>
  {/each}
</div>
