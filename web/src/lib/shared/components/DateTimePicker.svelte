<script lang="ts">
	import { CalendarDate, getLocalTimeZone, today, type DateValue } from '@internationalized/date';
	import { Calendar as CalendarIcon, Clock } from '@lucide/svelte';
	import { Calendar } from '#lib/shared/ui/calendar/index.js';
	import * as Popover from '#lib/shared/ui/popover/index.js';
	import { Input } from '#lib/shared/ui/input/index.js';

	interface Props {
		value: Date;
		withTime?: boolean;
		allowFuture?: boolean;
		maxYears?: number;
		class?: string;
	}

	let {
		value = $bindable(),
		withTime = true,
		allowFuture = true,
		maxYears = 25,
		class: className = ''
	}: Props = $props();

	let open = $state(false);
	const tz = getLocalTimeZone();

	const safeDate = $derived(
		value instanceof Date && !Number.isNaN(value.getTime()) ? value : new Date()
	);

	const calendarValue = $derived(
		new CalendarDate(safeDate.getFullYear(), safeDate.getMonth() + 1, safeDate.getDate())
	);

	const timeValue = $derived(
		`${String(safeDate.getHours()).padStart(2, '0')}:${String(safeDate.getMinutes()).padStart(2, '0')}`
	);

	const formattedDate = $derived.by(() => {
		const isCurrentYear = safeDate.getFullYear() === new Date().getFullYear();
		return safeDate
			.toLocaleDateString('ru-RU', {
				day: 'numeric',
				month: 'short',
				...(isCurrentYear ? {} : { year: 'numeric' })
			})
			.replace(/\.$/, '');
	});

	function clampToNow(candidate: Date): Date {
		if (allowFuture) return candidate;
		const now = new Date();
		return candidate > now ? now : candidate;
	}

	function handleDateChange(next: DateValue | undefined) {
		if (!next) return;
		const updated = new Date(safeDate);
		updated.setFullYear(next.year, next.month - 1, next.day);
		value = clampToNow(updated);
		if (!withTime) open = false;
	}

	function handleTimeChange(e: Event) {
		const input = e.currentTarget as HTMLInputElement;
		const raw = input.value.trim();

		if (!raw) {
			const updated = new Date(safeDate);
			updated.setHours(0, 0, 0, 0);
			value = updated;
			input.value = '00:00';
			return;
		}

		const [h, m] = raw.split(':').map(Number);
		if (Number.isNaN(h) || Number.isNaN(m)) {
			input.value = timeValue;
			return;
		}

		const updated = new Date(safeDate);
		updated.setHours(h, m, 0, 0);
		const clamped = clampToNow(updated);
		value = clamped;
		input.value = `${String(clamped.getHours()).padStart(2, '0')}:${String(clamped.getMinutes()).padStart(2, '0')}`;
	}
</script>

<Popover.Root bind:open>
	<Popover.Trigger
		class={[
			'flex h-10 w-full items-center justify-between gap-2 rounded-xl border border-input bg-background px-3 text-[15px] font-medium text-foreground shadow-xs transition-colors outline-none hover:bg-muted/50 focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50 dark:bg-input/30 dark:hover:bg-input/50',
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
		avoidCollisions={true}
		sticky="always"
		collisionPadding={12}
		class="w-auto rounded-2xl p-3"
	>
		<div class="flex items-stretch gap-3">
			<Calendar
				type="single"
				locale="ru-RU"
				captionLayout="dropdown"
				fixedWeeks={true}
				value={calendarValue}
				maxValue={allowFuture ? today(tz).add({ years: maxYears }) : today(tz)}
				onValueChange={handleDateChange}
				class="bg-transparent p-0 [&_[data-outside-month]]:pointer-events-none [&_[data-outside-month]]:invisible [&_[data-slot=calendar-day]]:h-7.5 [&_[data-slot=calendar-day]]:w-9.5 [&_[data-slot=calendar-head-cell]]:w-9.5"
			/>

			{#if withTime}
				<div class="flex w-28 shrink-0 flex-col justify-between border-l border-foreground/10 pl-3">
					<div class="flex flex-col gap-2">
						<span class="flex items-center gap-1.5 text-xs font-medium text-muted-foreground">
							<Clock class="size-3.5" />
							<span>Время</span>
						</span>
						<Input
							type="time"
							value={timeValue}
							onchange={handleTimeChange}
							class="h-9 w-full rounded-xl border-foreground/10 bg-background/45 text-center text-sm font-semibold tabular-nums"
						/>
					</div>

					<button
						type="button"
						onclick={() => (open = false)}
						class="apple-glass-primary h-8.5 w-full rounded-xl text-xs font-semibold"
					>
						Готово
					</button>
				</div>
			{/if}
		</div>
	</Popover.Content>
</Popover.Root>
