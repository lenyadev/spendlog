<script lang="ts">
	import { CalendarDate, getLocalTimeZone, today, type DateValue } from '@internationalized/date';
	import { Calendar as CalendarIcon, Clock } from '@lucide/svelte';
	import { Calendar } from '#lib/shared/ui/calendar/index.js';
	import * as Popover from '#lib/shared/ui/popover/index.js';
	import { Input } from '#lib/shared/ui/input/index.js';

	interface Props {
		value: Date;
		withTime?: boolean;
		maxYears?: number;
		class?: string;
	}

	let {
		value = $bindable(),
		withTime = true,
		maxYears = 25,
		class: className = ''
	}: Props = $props();

	let open = $state(false);
	const tz = getLocalTimeZone();

	const calendarValue = $derived(
		new CalendarDate(value.getFullYear(), value.getMonth() + 1, value.getDate())
	);

	const timeValue = $derived(
		`${String(value.getHours()).padStart(2, '0')}:${String(value.getMinutes()).padStart(2, '0')}`
	);

	const formattedDate = $derived.by(() => {
		const isCurrentYear = value.getFullYear() === new Date().getFullYear();
		return value
			.toLocaleDateString('ru-RU', {
				day: 'numeric',
				month: 'short',
				...(isCurrentYear ? {} : { year: 'numeric' })
			})
			.replace(/\.$/, '');
	});

	function handleDateChange(next: DateValue | undefined) {
		if (!next) return;
		const updated = new Date(value);
		updated.setFullYear(next.year, next.month - 1, next.day);
		value = updated;
		if (!withTime) open = false;
	}

	function handleTimeChange(e: Event) {
		const raw = (e.currentTarget as HTMLInputElement).value;
		const [h, m] = raw.split(':').map(Number);
		if (Number.isNaN(h) || Number.isNaN(m)) return;
		const updated = new Date(value);
		updated.setHours(h, m, 0, 0);
		value = updated;
	}
</script>

<Popover.Root bind:open>
	<Popover.Trigger
		class={[
			'flex h-10 w-full items-center justify-between gap-2 rounded-xl border border-input bg-background px-3 text-[15px] font-medium text-foreground transition-colors hover:bg-muted/40',
			className
		]}
	>
		<span class="truncate tabular-nums">
			{formattedDate}{withTime ? `, ${timeValue}` : ''}
		</span>
		<CalendarIcon class="size-4 shrink-0 text-muted-foreground" />
	</Popover.Trigger>

	<Popover.Content
		side="bottom"
		align="end"
		sideOffset={6}
		collisionPadding={16}
		class="z-50 w-auto rounded-2xl border-border bg-popover p-2.5 shadow-xl"
	>
		<Calendar
			type="single"
			locale="ru-RU"
			value={calendarValue}
			maxValue={today(tz).add({ years: maxYears })}
			onValueChange={handleDateChange}
			class="p-1"
		/>

		{#if withTime}
			<div class="mt-1.5 flex items-center justify-between gap-3 border-t border-border pt-2">
				<span class="flex items-center gap-1.5 text-sm font-medium text-muted-foreground">
					<Clock class="size-4" />
					<span>Время</span>
				</span>
				<Input
					type="time"
					value={timeValue}
					onchange={handleTimeChange}
					class="h-8 w-26 rounded-lg bg-background text-center text-sm font-semibold tabular-nums"
				/>
			</div>
		{/if}
	</Popover.Content>
</Popover.Root>
