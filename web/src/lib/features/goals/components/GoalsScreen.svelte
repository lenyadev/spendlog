<script lang="ts">
	import { Plus, PiggyBank, Target, TrendingUp } from '@lucide/svelte';
	import type { Schemas } from '#lib/api/client.js';
	import ConfirmDeleteDialog from '#lib/shared/components/ConfirmDeleteDialog.svelte';
	import { Button } from '#lib/shared/ui/button/index.js';
	import { GoalsState } from '../goals.svelte.js';
	import GoalCard from './GoalCard.svelte';
	import GoalFormModal from './GoalFormModal.svelte';
	import GoalContributionModal from './GoalContributionModal.svelte';
	import AnimatedMoney from '#lib/shared/components/AnimatedMoney.svelte';
	import ScreenSkeleton from '#lib/shared/components/ScreenSkeleton.svelte';

	const goals = new GoalsState();

	let formOpen = $state(false);
	let editingGoal = $state<Schemas['GoalRead'] | null>(null);
	let contributingGoal = $state<Schemas['GoalRead'] | null>(null);
	let deleteTarget = $state<Schemas['GoalRead'] | null>(null);

	async function confirmDelete() {
		if (!deleteTarget) return;
		const id = deleteTarget.id;
		deleteTarget = null;
		await goals.deleteGoal(id);
	}
</script>

<div class="flex flex-col gap-7">
	<!-- Шапка -->
	<header class="flex items-start justify-between gap-4">
		<div>
			<h1 class="text-4xl font-bold tracking-tight text-foreground">Цели</h1>
			<p class="mt-1.5 text-base text-muted-foreground">Накопления и финансовые планы</p>
		</div>

		<Button
			class="h-11 gap-2 rounded-xl px-4.5 text-[15px] font-semibold"
			onclick={() => {
				editingGoal = null;
				formOpen = true;
			}}
		>
			<Plus class="size-4.5" />
			<span>Добавить цель</span>
		</Button>
	</header>

	{#if goals.error}
		<div
			class="flex items-center justify-between rounded-2xl border border-destructive/30 bg-destructive/10 px-5 py-4 text-base font-medium text-destructive backdrop-blur-md"
			role="alert"
		>
			<span>{goals.error}</span>
			<Button variant="ghost" onclick={() => goals.load()}>Повторить</Button>
		</div>
	{/if}

	<!-- 3 верхние KPI-карточки -->
	<div class="grid grid-cols-3 gap-5">
		<div class="apple-glass apple-glass-interactive rounded-2xl p-6">
			<div class="flex items-center gap-3">
				<div
					class="flex size-10 items-center justify-center rounded-full bg-primary/15 text-success"
				>
					<PiggyBank class="size-5" />
				</div>
				<span class="text-[15px] font-medium text-muted-foreground">Накоплено всего</span>
			</div>
			<p class="mt-4 text-3xl font-bold tracking-tight text-foreground tabular-nums">
				<AnimatedMoney value={goals.totalSaved} />
			</p>
		</div>

		<div class="apple-glass apple-glass-interactive rounded-2xl p-6">
			<div class="flex items-center gap-3">
				<div
					class="flex size-10 items-center justify-center rounded-full bg-primary/15 text-success"
				>
					<Target class="size-5" />
				</div>
				<span class="text-[15px] font-medium text-muted-foreground">Общая сумма целей</span>
			</div>
			<p class="mt-4 text-3xl font-bold tracking-tight text-foreground tabular-nums">
				<AnimatedMoney value={goals.totalTarget} />
			</p>
		</div>

		<div class="apple-glass apple-glass-interactive rounded-2xl p-6">
			<div class="flex items-center gap-3">
				<div
					class="flex size-10 items-center justify-center rounded-full bg-primary/15 text-success"
				>
					<TrendingUp class="size-5" />
				</div>
				<span class="text-[15px] font-medium text-muted-foreground">Средний прогресс</span>
			</div>
			<p class="mt-4 text-3xl font-bold tracking-tight text-success tabular-nums">
				{goals.averageProgress}%
			</p>
		</div>
	</div>

	<!-- Список целей -->
	{#if goals.items.length > 0}
		<div class="flex flex-col gap-4">
			<div class="flex items-baseline gap-3">
				<h2 class="text-2xl font-bold tracking-tight text-foreground">Мои цели</h2>
				<span class="text-sm font-medium text-muted-foreground">
					{goals.items.length}
					{goals.items.length === 1 ? 'цель' : goals.items.length < 5 ? 'цели' : 'целей'}
				</span>
			</div>

			{#each goals.items as goal (goal.id)}
				<GoalCard
					{goal}
					oncontribute={(item) => (contributingGoal = item)}
					onedit={(item) => {
						editingGoal = item;
						formOpen = true;
					}}
					ondelete={(item) => (deleteTarget = item)}
					onloadcontributions={goals.listContributions}
					ondeletecontribution={goals.deleteContribution}
				/>
			{/each}
		</div>
	{:else if goals.loading && !goals.items.length}
		<ScreenSkeleton variant="cards" />
	{:else if !goals.loading && !goals.error}
		<div
			class="apple-glass flex flex-col items-center justify-center rounded-2xl border-dashed py-16 text-center"
		>
			<p class="text-base font-semibold text-foreground">Финансовых целей пока нет</p>
			<p class="mt-1.5 text-sm text-muted-foreground">
				Создайте первую цель, чтобы отслеживать прогресс накоплений
			</p>
		</div>
	{/if}
</div>

{#if formOpen}
	<GoalFormModal
		editing={editingGoal}
		onsave={async (payload) => {
			if (editingGoal) {
				await goals.updateGoal(editingGoal.id, payload);
			} else {
				await goals.createGoal(payload);
			}
		}}
		onclose={() => {
			formOpen = false;
			editingGoal = null;
		}}
	/>
{/if}

{#if contributingGoal}
	<GoalContributionModal
		goal={contributingGoal}
		onsave={goals.addContribution}
		onclose={() => (contributingGoal = null)}
	/>
{/if}

<ConfirmDeleteDialog
	open={deleteTarget !== null}
	title={deleteTarget ? `Удалить цель «${deleteTarget.name}»?` : 'Удалить цель?'}
	description="История взносов по этой цели также будет удалена."
	onconfirm={confirmDelete}
	oncancel={() => (deleteTarget = null)}
/>
