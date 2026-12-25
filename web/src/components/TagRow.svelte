<script lang="ts">
	import { Check, EllipsisVertical, Pencil, Trash, X } from '@lucide/svelte';
	import ConfirmDialog from './ConfirmDialog.svelte';
	import { Button } from '#lib/components/ui/button/index.js';
	import { Input } from '#lib/components/ui/input/index.js';
	import { ApiError, ValidationError } from '#lib/api/errors.js';
	import type { Tag } from '#lib/api/tags.js';

	type Props = {
		tag: Tag;
		onupdate: (name: string) => Promise<void>;
		ondelete: () => Promise<void>;
	};

	let { tag, onupdate, ondelete }: Props = $props();

	let menuOpen = $state(false);
	let menuRef = $state<HTMLDivElement | null>(null);

	let editing = $state(false);
	let editName = $state('');
	let renameError = $state('');
	let saving = $state(false);
	let editInput = $state<HTMLInputElement | null>(null);

	$effect(() => {
		if (editing) editInput?.focus();
	});

	$effect(() => {
		if (!menuOpen) return;
		function onPointerDown(e: PointerEvent) {
			if (menuRef && !menuRef.contains(e.target as Node)) {
				menuOpen = false;
			}
		}
		function onKeyDown(e: KeyboardEvent) {
			if (e.key === 'Escape') menuOpen = false;
		}
		document.addEventListener('pointerdown', onPointerDown);
		document.addEventListener('keydown', onKeyDown);
		return () => {
			document.removeEventListener('pointerdown', onPointerDown);
			document.removeEventListener('keydown', onKeyDown);
		};
	});

	let confirmOpen = $state(false);
	let deleteError = $state('');
	let removing = $state(false);

	function startEdit() {
		menuOpen = false;
		editName = tag.name;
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
			await onupdate(editName.trim());
			editing = false;
		} catch (e) {
			if (e instanceof ValidationError) {
				renameError = e.fields.name ?? 'Некорректные данные';
			} else if (e instanceof ApiError && e.status === 409) {
				renameError = 'Тег с таким названием уже есть';
			} else {
				renameError = 'Не удалось обновить тег';
			}
		} finally {
			saving = false;
		}
	}

	function askDelete() {
		menuOpen = false;
		deleteError = '';
		confirmOpen = true;
	}

	async function handleDelete() {
		deleteError = '';
		removing = true;
		try {
			await ondelete();
			confirmOpen = false;
		} catch {
			deleteError = 'Не удалось удалить тег';
		} finally {
			removing = false;
		}
	}
</script>

{#if editing}
	<form class="flex flex-col gap-2 sm:flex-row sm:items-center" onsubmit={handleUpdate}>
		<div class="flex min-w-0 flex-1 items-center gap-1.5">
			<Input
				class="h-9 min-w-0 flex-1"
				name="name"
				aria-label="Название тега"
				bind:value={editName}
				bind:ref={editInput}
				onkeydown={(e) => e.key === 'Escape' && cancelEdit()}
			/>
		</div>
		<div class="flex items-center gap-1.5">
			<Button
				type="submit"
				variant="ghost"
				size="icon"
				class="size-8 shrink-0 text-success hover:bg-success/10 hover:text-success"
				aria-label="Сохранить"
				disabled={saving}
			>
				<Check class="size-4" />
			</Button>
			<Button
				type="button"
				variant="ghost"
				size="icon"
				class="size-8 shrink-0 text-muted-foreground hover:text-foreground"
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
	<div class="flex items-center justify-between gap-3">
		<div class="min-w-0 flex-1">
			<div class="truncate text-sm font-medium">{tag.name}</div>
		</div>
		<div class="relative shrink-0" bind:this={menuRef}>
			<Button
				type="button"
				variant="ghost"
				size="icon"
				class="size-8 text-muted-foreground hover:text-foreground"
				aria-label="Действия с тегом"
				aria-haspopup="menu"
				aria-expanded={menuOpen}
				onclick={() => (menuOpen = !menuOpen)}
			>
				<EllipsisVertical class="size-4" />
			</Button>

			{#if menuOpen}
				<div
					role="menu"
					class="absolute right-0 z-20 mt-1 w-40 rounded-lg border border-border bg-popover p-1 text-popover-foreground shadow-md"
				>
					<button
						type="button"
						role="menuitem"
						onclick={startEdit}
						class="flex w-full items-center gap-2 rounded-md px-2.5 py-1.5 text-left text-sm transition-colors hover:bg-muted"
					>
						<Pencil class="size-3.5 text-muted-foreground" />
						<span>Изменить</span>
					</button>
					<button
						type="button"
						role="menuitem"
						onclick={askDelete}
						class="flex w-full items-center gap-2 rounded-md px-2.5 py-1.5 text-left text-sm text-destructive transition-colors hover:bg-destructive/10"
					>
						<Trash class="size-3.5" />
						<span>Удалить</span>
					</button>
				</div>
			{/if}
		</div>
	</div>
{/if}

<ConfirmDialog
	bind:open={confirmOpen}
	title={`Удалить тег «${tag.name}»?`}
	description="Тег будет удалён из всех операций. Сами операции останутся"
	busy={removing}
	error={deleteError}
	onconfirm={handleDelete}
/>
