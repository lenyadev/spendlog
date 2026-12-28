<script lang="ts">
	import { Check, LogOut } from '@lucide/svelte';
	import { goto } from '$app/navigation';
	import { api } from '#lib/api/client.js';
	import { Button } from '#lib/shared/ui/button/index.js';
	import { Input } from '#lib/shared/ui/input/index.js';
	import { Label } from '#lib/shared/ui/label/index.js';
	import type { SettingsState } from '../settings.svelte.js';
	import { toast } from '#lib/shared/state/toast.svelte.js';

	interface Props {
		state: SettingsState;
	}

	let { state: st }: Props = $props();

	let needs = $state(50);
	let wants = $state(30);
	let future = $state(20);
	let startDay = $state(1);

	let synced = false;
	$effect(() => {
		if (st.app.ready && !synced) {
			synced = true;
			needs = st.app.settings.needs_percent;
			wants = st.app.settings.wants_percent;
			future = st.app.settings.future_percent;
			startDay = st.app.settings.period_start_day;
		}
	});

	let saving = $state(false);
	let saved = $state(false);
	let error = $state('');

	const sum = $derived(Number(needs || 0) + Number(wants || 0) + Number(future || 0));
	const valid = $derived(sum === 100 && startDay >= 1 && startDay <= 28);

	async function save(e: SubmitEvent) {
		e.preventDefault();
		if (!valid) return;
		saving = true;
		error = '';
		saved = false;
		try {
			await st.app.updateSettings({
				needs_percent: Number(needs),
				wants_percent: Number(wants),
				future_percent: Number(future),
				period_start_day: Number(startDay)
			});
			saved = true;
			setTimeout(() => (saved = false), 2500);
			toast.success('Настройки сохранены');
		} catch (err) {
			error = err instanceof Error ? err.message : 'Не удалось сохранить настройки';
		} finally {
			saving = false;
		}
	}

	async function logout() {
		await api('/auth/logout', { method: 'POST' }).catch(() => null);
		await goto('/login');
	}
</script>

<div class="flex flex-col gap-6">
	<form onsubmit={save} class="apple-glass flex flex-col gap-6 rounded-2xl p-7">
		<div>
			<h2 class="text-2xl font-bold tracking-tight text-foreground">
				Распределение дохода и период
			</h2>
			<p class="mt-1 text-[15px] text-muted-foreground">
				Пропорции используются для расчёта плановых трат на Главной и в Бюджете
			</p>
		</div>

		<div class="grid grid-cols-3 gap-5">
			<div class="flex flex-col gap-2">
				<Label for="pct-needs" class="text-[15px] font-medium text-muted-foreground">Нужды, %</Label
				>
				<Input
					id="pct-needs"
					type="number"
					min="0"
					max="100"
					bind:value={needs}
					class="h-12 rounded-xl border-foreground/10 bg-background/45 px-4 text-lg font-bold tabular-nums"
				/>
			</div>

			<div class="flex flex-col gap-2">
				<Label for="pct-wants" class="text-[15px] font-medium text-muted-foreground"
					>Желания, %</Label
				>
				<Input
					id="pct-wants"
					type="number"
					min="0"
					max="100"
					bind:value={wants}
					class="h-12 rounded-xl border-foreground/10 bg-background/45 px-4 text-lg font-bold tabular-nums"
				/>
			</div>

			<div class="flex flex-col gap-2">
				<Label for="pct-future" class="text-[15px] font-medium text-muted-foreground">
					Накопления, %
				</Label>
				<Input
					id="pct-future"
					type="number"
					min="0"
					max="100"
					bind:value={future}
					class="h-12 rounded-xl border-foreground/10 bg-background/45 px-4 text-lg font-bold tabular-nums"
				/>
			</div>
		</div>

		<div
			class="flex items-center justify-between rounded-xl border border-foreground/8 bg-background/35 px-5 py-3.5 text-[15px]"
		>
			<span class="text-muted-foreground">Сумма долей должна составлять 100%</span>
			<span
				class={['text-base font-bold tabular-nums', sum === 100 ? 'text-success' : 'text-expense']}
			>
				{sum}% / 100%
			</span>
		</div>

		<div class="flex flex-col gap-2 sm:max-w-sm">
			<Label for="start-day" class="text-[15px] font-medium text-muted-foreground">
				День начала расчётного месяца (1–28)
			</Label>
			<Input
				id="start-day"
				type="number"
				min="1"
				max="28"
				bind:value={startDay}
				class="h-12 rounded-xl border-foreground/10 bg-background/45 px-4 text-lg font-bold tabular-nums"
			/>
		</div>

		{#if error}
			<p class="rounded-xl bg-destructive/15 px-4 py-3 text-[15px] font-medium text-destructive">
				{error}
			</p>
		{/if}

		<div class="flex items-center gap-4">
			<Button
				type="submit"
				disabled={!valid || saving}
				class="h-11 rounded-xl px-6 text-[15px] font-semibold text-white"
			>
				{saving ? 'Сохранение…' : 'Сохранить изменения'}
			</Button>

			{#if saved}
				<span class="inline-flex items-center gap-2 text-[15px] font-semibold text-success">
					<Check class="size-4.5" />
					Сохранено
				</span>
			{/if}
		</div>
	</form>

	<!-- Профиль и выход -->
	<div class="apple-glass flex items-center justify-between gap-4 rounded-2xl p-7">
		<div>
			<h2 class="text-xl font-bold text-foreground">Аккаунт</h2>
			<p class="mt-1 text-[15px] text-muted-foreground">{st.user?.email ?? 'Пользователь'}</p>
		</div>

		<Button
			variant="ghost"
			onclick={logout}
			class="h-11 gap-2 rounded-xl border border-destructive/25 bg-destructive/10 px-5 text-[15px] font-semibold text-destructive hover:bg-destructive/20"
		>
			<LogOut class="size-4.5" />
			<span>Выйти</span>
		</Button>
	</div>
</div>
