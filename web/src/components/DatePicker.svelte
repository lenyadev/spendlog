<script lang="ts">
	import CalendarIcon from '@lucide/svelte/icons/calendar';
	import { parseDate, type DateValue } from '@internationalized/date';
	import { Calendar } from '#lib/components/ui/calendar/index.js';
	import * as Popover from '#lib/components/ui/popover/index.js';
	import { cn } from '#lib/utils.js';

	let {
		id,
		value = $bindable(''),
		withTime = false,
		placeholder,
		ariaLabel,
		ariaInvalid = false,
		ariaDescribedby,
		onchange,
		class: className
	}: {
		id?: string;
		value?: string;
		withTime?: boolean;
		placeholder?: string;
		ariaLabel?: string;
		ariaInvalid?: boolean;
		ariaDescribedby?: string;
		onchange?: (value: string) => void;
		class?: string;
	} = $props();

	let open = $state(false);

	const datePart = $derived(value.split('T')[0] ?? '');
	const timePart = $derived(value.split('T')[1]?.slice(0, 5) ?? '00:00');

	const calendarValue = $derived.by(() => {
		if (!datePart) return undefined;
		try {
			return parseDate(datePart);
		} catch {
			return undefined;
		}
	});

	const displayText = $derived.by(() => {
		if (!datePart) {
			return placeholder ?? (withTime ? 'Выберите дату и время' : 'Выберите дату');
		}
		const [y, m, d] = datePart.split('-');
		if (!d || !m || !y) return value;
		return withTime ? `${d}.${m}.${y}, ${timePart}` : `${d}.${m}.${y}`;
	});

	function updateValue(next: string) {
		value = next;
		onchange?.(next);
	}

	function handleDateSelect(v: DateValue | undefined) {
		if (!v) return;
		if (withTime) {
			updateValue(`${v.toString()}T${timePart}`);
		} else {
			updateValue(v.toString());
			open = false;
		}
	}

	function handleTimeChange(newTime: string) {
		if (!newTime) return;
		const baseDate = datePart || new Date().toISOString().slice(0, 10);
		updateValue(`${baseDate}T${newTime}`);
	}
</script>

<Popover.Root bind:open>
	<Popover.Trigger
		{id}
		aria-label={ariaLabel}
		aria-invalid={ariaInvalid}
		aria-describedby={ariaDescribedby}
		class={cn(
			'flex h-9 w-full items-center justify-between gap-2 rounded-lg border border-input bg-background px-3 py-2 text-sm shadow-xs ring-offset-background transition-colors outline-none focus-visible:ring-2 focus-visible:ring-ring disabled:cursor-not-allowed disabled:opacity-50 dark:bg-input/30 dark:hover:bg-input/50',
			!datePart && 'text-muted-foreground',
			className
		)}
	>
		<span class="truncate tabular-nums">{displayText}</span>
		<CalendarIcon class="size-4 shrink-0 text-muted-foreground opacity-60" />
	</Popover.Trigger>
	<Popover.Content
		class="max-h-[var(--bits-popover-content-available-height)] w-auto overflow-y-auto p-0"
		align="start"
		collisionPadding={12}
	>
		<Calendar
			type="single"
			locale="ru"
			weekStartsOn={1}
			value={calendarValue}
			onValueChange={handleDateSelect}
		/>
		{#if withTime}
			<div class="flex items-center justify-between border-t border-border/60 px-3 py-2.5">
				<span class="text-xs font-medium text-muted-foreground">Время</span>
				<input
					type="time"
					value={timePart}
					onchange={(e) => handleTimeChange(e.currentTarget.value)}
					class="rounded-lg border border-input bg-background/60 px-2 py-1 text-sm tabular-nums outline-none"
				/>
			</div>
		{/if}
	</Popover.Content>
</Popover.Root>
