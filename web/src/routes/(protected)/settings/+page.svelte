<script lang="ts">
	import { onMount } from 'svelte';
	import { Scale, Settings2, UserRound } from '@lucide/svelte';
	import Alert from '#components/Alert.svelte';
	import AllocationSettingsDialog from '#components/AllocationSettingsDialog.svelte';
	import GroupDot from '#components/GroupDot.svelte';
	import ListSkeleton from '#components/ListSkeleton.svelte';
	import PageHeader from '#components/PageHeader.svelte';
	import { Button } from '#lib/components/ui/button/index.js';
	import * as Card from '#lib/components/ui/card/index.js';
	import { getMe, type UserProfile, type UserSettings } from '#lib/api/users.js';
	import { CATEGORY_GROUP_MAP } from '#lib/constants/categoryGroups.js';
	import { ensureUserSettings, userSettings } from '#lib/stores/userSettings.js';

	let profile = $state<UserProfile | null>(null);
	let settings = $state<UserSettings | null>(null);
	let loading = $state(true);
	let error = $state('');
	let dialogOpen = $state(false);

	onMount(async () => {
		try {
			const [me, userSettingsValue] = await Promise.all([getMe(), ensureUserSettings()]);
			profile = me;
			userSettings.subscribe((value) => (settings = value))();
		} catch {
			error = 'Не удалось загрузить настройки профиля';
		} finally {
			loading = false;
		}
	});
</script>

<svelte:head>
	<title>Настройки · Spendlog</title>
</svelte:head>

<div class="grid gap-4 md:gap-6">
	<PageHeader title="Настройки" subtitle="Профиль и параметры расчёта бюджета" />

	<Alert message={error} />

	{#if loading}
		<ListSkeleton rows={3} />
	{:else if profile && settings}
		<Card.Root>
			<Card.Header>
				<Card.Title class="flex items-center gap-2">
					<UserRound class="size-5 text-primary" aria-hidden="true" />
					Аккаунт
				</Card.Title>
			</Card.Header>
			<Card.Content>
				<div class="grid gap-1">
					<span class="text-xs text-muted-foreground">Электронная почта</span>
					<span class="text-sm font-medium">{profile.email}</span>
				</div>
			</Card.Content>
		</Card.Root>

		<Card.Root>
			<Card.Header class="flex flex-row items-center justify-between gap-2">
				<Card.Title class="flex items-center gap-2">
					<Scale class="size-5 text-primary" aria-hidden="true" />
					Пропорции бюджета
				</Card.Title>
				<Button variant="outline" size="sm" class="gap-1.5" onclick={() => (dialogOpen = true)}>
					<Settings2 class="size-4" />
					<span>Изменить</span>
				</Button>
			</Card.Header>
			<Card.Content class="grid gap-3 sm:grid-cols-3">
				<div class="flex items-center justify-between rounded-lg border bg-muted/25 px-3.5 py-3">
					<span class="flex items-center gap-2 text-sm font-medium">
						<GroupDot group="needs" />
						<span>{CATEGORY_GROUP_MAP.needs.label}</span>
					</span>
					<span class="text-base font-semibold tabular-nums">{settings.needs_percent}%</span>
				</div>
				<div class="flex items-center justify-between rounded-lg border bg-muted/25 px-3.5 py-3">
					<span class="flex items-center gap-2 text-sm font-medium">
						<GroupDot group="wants" />
						<span>{CATEGORY_GROUP_MAP.wants.label}</span>
					</span>
					<span class="text-base font-semibold tabular-nums">{settings.wants_percent}%</span>
				</div>
				<div class="flex items-center justify-between rounded-lg border bg-muted/25 px-3.5 py-3">
					<span class="flex items-center gap-2 text-sm font-medium">
						<GroupDot group="future" />
						<span>{CATEGORY_GROUP_MAP.future.label}</span>
					</span>
					<span class="text-base font-semibold tabular-nums">{settings.future_percent}%</span>
				</div>
			</Card.Content>
		</Card.Root>

		<AllocationSettingsDialog
			bind:open={dialogOpen}
			initial={{
				needs: settings.needs_percent,
				wants: settings.wants_percent,
				future: settings.future_percent,
				periodStartDay: settings.period_start_day
			}}
			onsaved={(updated) => {
				settings = updated;
			}}
		/>
	{/if}
</div>
