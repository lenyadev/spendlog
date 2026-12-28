<script lang="ts">
	import { Plus, Trash, Tag, Pencil, Check, X, Sparkles } from '@lucide/svelte';
	import type { Schemas } from '#lib/api/client.js';
	import {
		categoryGroups,
		categoryIcons,
		groupLabels,
		getCategoryIcon,
		type IconKey
	} from '#lib/shared/utils/category-icons.js';
	import GroupDot from '#lib/shared/components/GroupDot.svelte';
	import { Button } from '#lib/shared/ui/button/index.js';
	import { Input } from '#lib/shared/ui/input/index.js';
	import * as Select from '#lib/shared/ui/select/index.js';
	import * as Popover from '#lib/shared/ui/popover/index.js';
	import type { SettingsState } from '../settings.svelte.js';

	interface Props {
		state: SettingsState;
	}

	let { state: st }: Props = $props();

	const iconLabels: Record<IconKey, string> = {
		food: 'Еда и кафе',
		transport: 'Транспорт',
		housing: 'Жильё',
		health: 'Здоровье',
		shopping: 'Покупки',
		entertainment: 'Развлечения',
		telecom: 'Связь и интернет',
		education: 'Образование',
		clothes: 'Одежда',
		gifts: 'Подарки',
		sport: 'Спорт',
		travel: 'Путешествия',
		pets: 'Питомцы',
		salary: 'Зарплата и доход',
		savings: 'Накопления',
		other: 'Другое'
	};

	const iconEntries = Object.entries(categoryIcons) as [IconKey, typeof categoryIcons.food][];

	let catName = $state('');
	let catGroup = $state<Schemas['CategoryGroup'] | 'none'>('needs');
	let catIcon = $state<IconKey>('food');
	let createIconOpen = $state(false);
	let catBusy = $state(false);

	let editingId = $state<number | null>(null);
	let editName = $state('');
	let editGroup = $state<Schemas['CategoryGroup'] | 'none'>('needs');
	let editIcon = $state<IconKey>('other');
	let editIconOpen = $state(false);

	let tagName = $state('');
	let tagBusy = $state(false);

	const SelectedCreateIcon = $derived(getCategoryIcon(catIcon));

	let defaultsBusy = $state(false);

	async function addCategory(e: SubmitEvent) {
		e.preventDefault();
		if (!catName.trim()) return;
		catBusy = true;
		try {
			await st.createCategory({
				name: catName.trim(),
				group: catGroup === 'none' ? null : catGroup,
				icon: catIcon
			});
			catName = '';
			catIcon = 'food';
		} finally {
			catBusy = false;
		}
	}

	function startEdit(cat: Schemas['CategoryRead']) {
		editingId = cat.id;
		editName = cat.name;
		editGroup = cat.group ?? 'none';
		editIcon = cat.icon ?? 'other';
	}

	async function saveEdit(id: number) {
		if (!editName.trim()) return;
		await st.updateCategory(id, {
			name: editName.trim(),
			group: editGroup === 'none' ? null : editGroup,
			icon: editIcon
		});
		editingId = null;
	}

	async function addTag(e: SubmitEvent) {
		e.preventDefault();
		if (!tagName.trim()) return;
		tagBusy = true;
		try {
			await st.createTag(tagName.trim());
			tagName = '';
		} finally {
			tagBusy = false;
		}
	}
</script>

<div class="flex flex-col gap-6">
	<!-- Категории -->
	<section class="apple-glass flex flex-col gap-6 rounded-2xl p-7">
		<div class="flex flex-wrap items-center justify-between gap-3">
			<h2 class="text-2xl font-bold tracking-tight text-foreground">Категории</h2>

			<Button
				type="button"
				variant="outline"
				disabled={defaultsBusy}
				onclick={async () => {
					defaultsBusy = true;
					try {
						await st.createDefaultCategories();
					} finally {
						defaultsBusy = false;
					}
				}}
				class="h-9.5 gap-2 rounded-xl px-3.5 text-sm font-semibold"
			>
				<Sparkles class="size-4 text-success" />
				<span>{defaultsBusy ? 'Добавление…' : 'Добавить базовый набор'}</span>
			</Button>
		</div>

		<form onsubmit={addCategory} class="flex items-center gap-3">
			<Popover.Root bind:open={createIconOpen}>
				<Popover.Trigger
					type="button"
					aria-label="Выбрать иконку категории"
					title={iconLabels[catIcon]}
					class="flex size-11 shrink-0 items-center justify-center rounded-xl border border-foreground/10 bg-background/45 text-foreground transition-colors hover:bg-foreground/8"
				>
					<SelectedCreateIcon class="size-5" />
				</Popover.Trigger>
				<Popover.Content align="start" class="w-72 p-3">
					<p class="mb-2.5 px-1 text-sm font-semibold text-muted-foreground">Иконка категории</p>
					<div class="grid grid-cols-4 gap-2">
						{#each iconEntries as [key, IconComp] (key)}
							<button
								type="button"
								title={iconLabels[key]}
								aria-label={iconLabels[key]}
								onclick={() => {
									catIcon = key;
									createIconOpen = false;
								}}
								class={[
									'flex h-11 items-center justify-center rounded-xl transition-colors',
									catIcon === key
										? 'bg-primary text-white'
										: 'text-muted-foreground hover:bg-foreground/8 hover:text-foreground'
								]}
							>
								<IconComp class="size-5" />
							</button>
						{/each}
					</div>
				</Popover.Content>
			</Popover.Root>

			<Input
				placeholder="Новая категория..."
				bind:value={catName}
				class="h-11 flex-1 rounded-xl border-foreground/10 bg-background/45 px-4 text-base"
			/>

			<Select.Root type="single" bind:value={catGroup}>
				<Select.Trigger class="h-11 w-48 rounded-xl bg-background/45 px-4 text-[15px] font-medium">
					{catGroup === 'none' ? 'Без группы' : groupLabels[catGroup].title}
				</Select.Trigger>
				<Select.Content>
					{#each categoryGroups as g (g.value)}
						<Select.Item value={g.value} label={g.title} />
					{/each}
					<Select.Item value="none" label="Без группы" />
				</Select.Content>
			</Select.Root>

			<Button
				type="submit"
				disabled={catBusy || !catName.trim()}
				class="h-11 gap-2 rounded-xl px-5 text-[15px] font-semibold text-white"
			>
				<Plus class="size-4.5" />
				<span>Добавить</span>
			</Button>
		</form>

		<div class="divide-y divide-foreground/8">
			{#each st.app.categories as cat (cat.id)}
				{#if editingId === cat.id}
					{@const EditIconComp = getCategoryIcon(editIcon)}
					<div class="flex items-center gap-3 py-3">
						<Popover.Root bind:open={editIconOpen}>
							<Popover.Trigger
								type="button"
								class="flex size-10 shrink-0 items-center justify-center rounded-xl border border-foreground/10 bg-background/50 text-foreground hover:bg-foreground/8"
							>
								<EditIconComp class="size-5" />
							</Popover.Trigger>
							<Popover.Content align="start" class="w-72 p-3">
								<div class="grid grid-cols-4 gap-2">
									{#each iconEntries as [key, IconComp] (key)}
										<button
											type="button"
											title={iconLabels[key]}
											onclick={() => {
												editIcon = key;
												editIconOpen = false;
											}}
											class={[
												'flex h-11 items-center justify-center rounded-xl transition-colors',
												editIcon === key
													? 'bg-primary text-white'
													: 'text-muted-foreground hover:bg-foreground/8 hover:text-foreground'
											]}
										>
											<IconComp class="size-5" />
										</button>
									{/each}
								</div>
							</Popover.Content>
						</Popover.Root>

						<Input
							bind:value={editName}
							class="h-10 flex-1 rounded-xl border-foreground/10 bg-background/50 px-3.5 text-base"
						/>

						<Select.Root type="single" bind:value={editGroup}>
							<Select.Trigger
								class="h-10 w-44 rounded-xl bg-background/50 px-3.5 text-[15px] font-medium"
							>
								{editGroup === 'none' ? 'Без группы' : groupLabels[editGroup].title}
							</Select.Trigger>
							<Select.Content>
								{#each categoryGroups as g (g.value)}
									<Select.Item value={g.value} label={g.title} />
								{/each}
								<Select.Item value="none" label="Без группы" />
							</Select.Content>
						</Select.Root>

						<button
							type="button"
							aria-label="Сохранить"
							onclick={() => saveEdit(cat.id)}
							class="flex size-10 items-center justify-center rounded-xl bg-primary/15 text-success hover:bg-primary/25"
						>
							<Check class="size-4.5" />
						</button>

						<button
							type="button"
							aria-label="Отмена"
							onclick={() => (editingId = null)}
							class="flex size-10 items-center justify-center rounded-xl text-muted-foreground hover:bg-foreground/8"
						>
							<X class="size-4.5" />
						</button>
					</div>
				{:else}
					{@const CatIcon = getCategoryIcon(cat.icon)}
					<div class="group flex items-center justify-between gap-4 py-3.5 first:pt-1 last:pb-1">
						<div class="flex min-w-0 items-center gap-3.5">
							<div
								class="flex size-10 shrink-0 items-center justify-center rounded-xl bg-secondary/75 text-foreground"
							>
								<CatIcon class="size-5" />
							</div>
							<span class="truncate text-base font-semibold text-foreground">{cat.name}</span>
						</div>

						<div class="flex items-center gap-3">
							{#if cat.group}
								<span
									class="mr-2 inline-flex items-center gap-2 text-sm font-medium text-muted-foreground"
								>
									<GroupDot group={cat.group} />
									{groupLabels[cat.group].title}
								</span>
							{:else}
								<span class="mr-2 text-sm text-muted-foreground/70">Без группы</span>
							{/if}

							<button
								type="button"
								aria-label="Редактировать категорию"
								onclick={() => startEdit(cat)}
								class="flex size-9 items-center justify-center rounded-xl text-muted-foreground opacity-0 transition-all group-hover:opacity-100 hover:bg-foreground/8 hover:text-foreground"
							>
								<Pencil class="size-4" />
							</button>

							<button
								type="button"
								aria-label="Удалить категорию"
								onclick={() => st.deleteCategory(cat.id)}
								class="flex size-9 items-center justify-center rounded-xl text-muted-foreground opacity-0 transition-all group-hover:opacity-100 hover:bg-destructive/15 hover:text-destructive"
							>
								<Trash class="size-4" />
							</button>
						</div>
					</div>
				{/if}
			{/each}
		</div>
	</section>

	<!-- Теги -->
	<section class="apple-glass flex flex-col gap-6 rounded-2xl p-7">
		<h2 class="text-2xl font-bold tracking-tight text-foreground">Теги</h2>

		<form onsubmit={addTag} class="flex items-center gap-3 sm:max-w-xl">
			<Input
				placeholder="Новый тег..."
				bind:value={tagName}
				class="h-11 flex-1 rounded-xl border-foreground/10 bg-background/45 px-4 text-base"
			/>
			<Button
				type="submit"
				disabled={tagBusy || !tagName.trim()}
				class="h-11 gap-2 rounded-xl px-5 text-[15px] font-semibold text-white"
			>
				<Plus class="size-4.5" />
				<span>Добавить</span>
			</Button>
		</form>
		{#if st.app.tags.length > 0}
			<div class="flex flex-wrap gap-2.5">
				{#each st.app.tags as tag (tag.id)}
					<span
						class="inline-flex items-center gap-2.5 rounded-xl border border-foreground/10 bg-background/40 px-4 py-2 text-[15px] font-medium text-foreground"
					>
						<Tag class="size-4 text-muted-foreground" />
						<span>{tag.name}</span>
						<button
							type="button"
							aria-label="Удалить тег"
							onclick={() => st.deleteTag(tag.id)}
							class="rounded-lg p-1 text-muted-foreground transition-colors hover:bg-destructive/15 hover:text-destructive"
						>
							<Trash class="size-4" />
						</button>
					</span>
				{/each}
			</div>
		{:else}
			<p class="text-[15px] text-muted-foreground">Тегов пока нет — добавьте первый выше.</p>
		{/if}
	</section>
</div>
