<script lang="ts">
	import { onMount } from 'svelte';
	import { Bell, Clock, Globe } from '@lucide/svelte';
	import { Switch } from '#lib/shared/ui/switch/index.js';
	import * as Select from '#lib/shared/ui/select/index.js';
	import { Label } from '#lib/shared/ui/label/index.js';
	import { Input } from '#lib/shared/ui/input/index.js';
	import Skeleton from '#lib/shared/components/Skeleton.svelte';
	import TelegramIntegrationCard from './TelegramIntegrationCard.svelte';
	import type { SettingsState, TelegramNotificationSettings } from '../settings.svelte.js';

	interface Props {
		state: SettingsState;
	}

	let { state }: Props = $props();

	const browserTz = Intl.DateTimeFormat().resolvedOptions().timeZone;
	const baseTimezones = [
		{ value: 'Europe/Kaliningrad', label: 'Калининград (UTC+2)' },
		{ value: 'Europe/Moscow', label: 'Москва (UTC+3)' },
		{ value: 'Europe/Samara', label: 'Самара (UTC+4)' },
		{ value: 'Asia/Yekaterinburg', label: 'Екатеринбург (UTC+5)' },
		{ value: 'Asia/Omsk', label: 'Омск (UTC+6)' },
		{ value: 'Asia/Krasnoyarsk', label: 'Красноярск (UTC+7)' },
		{ value: 'Asia/Irkutsk', label: 'Иркутск (UTC+8)' },
		{ value: 'Asia/Yakutsk', label: 'Якутск (UTC+9)' },
		{ value: 'Asia/Vladivostok', label: 'Владивосток (UTC+10)' },
		{ value: 'Asia/Kamchatka', label: 'Камчатка (UTC+12)' },
		{ value: 'UTC', label: 'UTC (UTC+0)' }
	];

	const timezoneOptions = $derived.by(() => {
		const list = [...baseTimezones];
		const currentTz = state.telegramNotifications?.timezone;
		for (const candidate of [browserTz, currentTz]) {
			if (candidate && !list.some((item) => item.value === candidate)) {
				list.unshift({ value: candidate, label: `${candidate} (текущий)` });
			}
		}
		return list;
	});

	const selectedTimezoneLabel = $derived(
		timezoneOptions.find((tz) => tz.value === state.telegramNotifications?.timezone)?.label ??
			'Выберите часовой пояс'
	);

	type ToggleKey = Exclude<keyof TelegramNotificationSettings, 'timezone' | 'notify_time'>;

	const notificationSwitches: { key: ToggleKey; title: string; description: string }[] = [
		{
			key: 'daily_summary_enabled',
			title: 'Ежедневная сводка',
			description: 'Итоги расходов за день и остаток дневного бюджета в выбранное время'
		},
		{
			key: 'weekly_summary_enabled',
			title: 'Еженедельная сводка',
			description: 'Общая сумма трат и топ-3 категории каждую неделю по воскресеньям'
		},
		{
			key: 'empty_day_reminder_enabled',
			title: 'Напоминание записать траты',
			description: 'Вечернее напоминание, если за день не добавлено ни одной операции'
		},
		{
			key: 'recurring_reminder_enabled',
			title: 'Напоминание о регулярном платеже',
			description: 'Предупреждение накануне запланированного списания'
		},
		{
			key: 'limit_warning_enabled',
			title: 'Предупреждения о лимитах (80% и 100%)',
			description: 'Уведомление при достижении 80% и 100% от лимита за период'
		}
	];

	onMount(() => {
		if (state.telegramStatus.linked && !state.telegramNotifications) {
			void state.loadTelegramNotifications();
		}
	});

	$effect(() => {
		if (
			state.telegramStatus.linked &&
			!state.telegramNotifications &&
			!state.telegramNotificationsLoading
		) {
			void state.loadTelegramNotifications();
		}
	});

	const notifyTimeShort = $derived(
		state.telegramNotifications?.notify_time
			? state.telegramNotifications.notify_time.slice(0, 5)
			: '21:00'
	);

	function handleTimezoneSelect(value: string) {
		if (!value || value === state.telegramNotifications?.timezone) return;
		void state.updateTelegramNotifications({ timezone: value });
	}

	function handleTimeChange(e: Event) {
		const raw = (e.currentTarget as HTMLInputElement).value;
		if (!raw) return;
		void state.updateTelegramNotifications({ notify_time: `${raw}:00` });
	}

	function handleToggle(key: ToggleKey, checked: boolean) {
		void state.updateTelegramNotifications({ [key]: checked });
	}
</script>

<div class="flex flex-col gap-6">
	<TelegramIntegrationCard {state} />

	{#if state.telegramStatus.linked}
		<div class="apple-glass flex flex-col gap-6 rounded-2xl p-7">
			<div class="flex items-start gap-3.5">
				<div
					class="flex size-11 shrink-0 items-center justify-center rounded-xl border border-foreground/10 bg-background/45 text-foreground"
				>
					<Bell class="size-5" />
				</div>
				<div>
					<h2 class="text-xl font-bold tracking-tight text-foreground">Уведомления и расписание</h2>
					<p class="mt-1 text-[15px] text-muted-foreground">
						Часовой пояс, время вечерних сводок и нужные напоминания в Telegram
					</p>
				</div>
			</div>

			{#if state.telegramNotificationsLoading && !state.telegramNotifications}
				<div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
					<div class="flex flex-col gap-2">
						<Skeleton class="h-4 w-28" />
						<Skeleton class="h-10 w-full" />
					</div>
					<div class="flex flex-col gap-2">
						<Skeleton class="h-4 w-36" />
						<Skeleton class="h-10 w-full" />
					</div>
				</div>

				<div
					class="flex flex-col divide-y divide-foreground/8 rounded-xl border border-foreground/10 bg-background/40"
				>
					{#each [1, 2, 3, 4, 5] as i (i)}
						<div class="flex items-center justify-between gap-4 px-4 py-3.5">
							<div class="flex flex-col gap-1.5">
								<Skeleton class="h-4 w-44" />
								<Skeleton class="h-3 w-72" />
							</div>
							<Skeleton class="h-6 w-11 shrink-0 rounded-full" />
						</div>
					{/each}
				</div>
			{:else if state.telegramNotifications}
				<div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
					<div class="flex flex-col gap-1.5">
						<Label
							for="tg-timezone"
							class="flex items-center gap-1.5 text-sm font-medium text-muted-foreground"
						>
							<Globe class="size-3.5" />
							<span>Часовой пояс</span>
						</Label>
						<Select.Root
							type="single"
							value={state.telegramNotifications.timezone}
							onValueChange={handleTimezoneSelect}
						>
							<Select.Trigger
								id="tg-timezone"
								class="h-10 w-full rounded-xl border-input bg-background/60 px-3 text-[15px] font-medium"
							>
								<span class="truncate">{selectedTimezoneLabel}</span>
							</Select.Trigger>
							<Select.Content class="rounded-xl">
								{#each timezoneOptions as tz (tz.value)}
									<Select.Item value={tz.value} label={tz.label}>
										{tz.label}
									</Select.Item>
								{/each}
							</Select.Content>
						</Select.Root>
					</div>

					<div class="flex flex-col gap-1.5">
						<Label
							for="tg-notify-time"
							class="flex items-center gap-1.5 text-sm font-medium text-muted-foreground"
						>
							<Clock class="size-3.5" />
							<span>Время уведомлений</span>
						</Label>
						<Input
							id="tg-notify-time"
							type="time"
							value={notifyTimeShort}
							onchange={handleTimeChange}
							class="h-10 rounded-xl border-input bg-background/60 px-3 text-[15px] font-semibold tabular-nums"
						/>
					</div>
				</div>

				<div
					class="flex flex-col divide-y divide-foreground/8 rounded-xl border border-foreground/10 bg-background/40"
				>
					{#each notificationSwitches as item (item.key)}
						{@const isChecked = state.telegramNotifications[item.key]}
						<div class="flex items-center justify-between gap-4 px-4 py-3.5">
							<div class="flex flex-col gap-0.5">
								<Label
									for={`switch-${item.key}`}
									class="cursor-pointer text-[15px] font-semibold text-foreground"
								>
									{item.title}
								</Label>
								<span class="text-xs text-muted-foreground">{item.description}</span>
							</div>

							<Switch
								id={`switch-${item.key}`}
								checked={isChecked}
								onCheckedChange={(v) => handleToggle(item.key, v)}
							/>
						</div>
					{/each}
				</div>
			{/if}
		</div>
	{/if}
</div>
