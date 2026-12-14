<script lang="ts">
	import { Check, Pencil, Trash, X } from '@lucide/svelte';
	import ConfirmDialog from './ConfirmDialog.svelte';
	import { Badge } from '#lib/components/ui/badge/index.js';
	import { Button } from '#lib/components/ui/button/index.js';
	import { Input } from '#lib/components/ui/input/index.js';
	import { ApiError, ValidationError } from '#lib/api/errors.js';
	import type { Category, CategoryGroup } from '#lib/api/categories.js';
	import { CATEGORY_GROUP_MAP } from '#lib/constants/categoryGroups.js';
	import GroupDot from './GroupDot.svelte';
	import GroupSelect from './GroupSelect.svelte';

	type Props = {
		category: Category;
		onupdate: (name: string, group: CategoryGroup | null) => Promise<void>;
		ondelete: () => Promise<void>;
	};
	let { category, onupdate, ondelete }: Props = $props();

	let editing = $state(false);
	let editGroup = $state<CategoryGroup | ''>('');
	let editName = $state('');
	let renameError = $state('');
	let saving = $state(false);
	let editInput = $state<HTMLInputElement | null>(null);
	$effect(() => {
		if (editing) editInput?.focus();
	});

	let confirmOpen = $state(false);
	let deleteError = $state('');
	let removing = $state(false);

	function startEdit() {
		editName = category.name;
		editGroup = category.group ?? '';
		renameError = '';
		editing = true;
	}

	function cancelEdit() {
		editing = false;
		renameError = '';
	}

	async function handleUpdate(event: SubmitEvent) {
		event.preventDefault();
		renameError = '';
		saving = true;
		try {
			await onupdate(editName.trim(), editGroup || null);
			editing = false;
		} catch (e) {
			if (e instanceof ValidationError) {
				renameError = e.fields.name ?? e.fields.group ?? 'Некорректные данные';
			} else if (e instanceof ApiError && e.status === 409) {
				renameError = 'Категория с таким названием уже есть';
			} else {
				renameError = 'Не удалось обновить категорию';
			}
		} finally {
			saving = false;
		}
	}

	function askDelete() {
		deleteError = '';
		confirmOpen = true;
	}

	async function handleDelete() {
		deleteError = '';
		removing = true;
		try {
			await ondelete();
			confirmOpen = false;
		} catch (e) {
			if (e instanceof ApiError && e.status === 409) {
				deleteError =
					'Нельзя удалить: в категории есть операции. Сначала удалите их или перенесите в другую категорию';
			} else {
				deleteError = 'Не удалось удалить категорию';
			}
		} finally {
			removing = false;
		}
	}
</script>

{#if editing}
	<form class="grid gap-2" onsubmit={handleUpdate}>
		<Input
			class="min-w-0"
			name="name"
			aria-label="Название категории"
			bind:value={editName}
			bind:ref={editInput}
			onkeydown={(e) => e.key === 'Escape' && cancelEdit()}
		/>
		<div class="flex items-center gap-1.5">
			<GroupSelect bind:value={editGroup} triggerClass="min-w-0 flex-1" />
			<Button
				type="submit"
				variant="ghost"
				size="icon"
				class="size-9 shrink-0 text-success hover:text-success"
				aria-label="Сохранить"
				disabled={saving}
			>
				<Check class="size-4" />
			</Button>
			<Button
				type="button"
				variant="ghost"
				size="icon"
				class="size-9 shrink-0 text-muted-foreground"
				aria-label="Отмена"
				onclick={cancelEdit}
			>
				<X class="size-4" />
			</Button>
		</div>
	</form>
	{#if renameError}
		<p role="alert" class="mt-1 text-sm text-destructive">{renameError}</p>
	{/if}
{:else}
	<div class="flex items-center justify-between gap-2">
		<div class="flex min-w-0 flex-1 items-center gap-2">
			<span class="truncate text-sm font-medium">{category.name}</span>
			{#if category.group}
				{@const meta = CATEGORY_GROUP_MAP[category.group]}
				<Badge
					variant="outline"
					class="shrink-0 gap-1.5 bg-muted/50 font-normal text-muted-foreground"
				>
					<GroupDot group={category.group} />
					{meta.label}
				</Badge>
			{/if}
		</div>
		<div class="flex shrink-0 items-center gap-1">
			<Button
				variant="ghost"
				size="icon"
				class="size-8 text-muted-foreground hover:text-foreground"
				aria-label="Редактировать"
				onclick={startEdit}
			>
				<Pencil class="size-4" />
			</Button>
			<Button
				variant="ghost"
				size="icon"
				class="size-8 text-destructive hover:bg-destructive/10 hover:text-destructive"
				aria-label="Удалить"
				onclick={askDelete}
			>
				<Trash class="size-4" />
			</Button>
		</div>
	</div>
{/if}

<ConfirmDialog
	bind:open={confirmOpen}
	title={`Удалить категорию «${category.name}»?`}
	description="Категорию с операциями удалить нельзя."
	busy={removing}
	error={deleteError}
	onconfirm={handleDelete}
/>
