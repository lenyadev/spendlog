<script lang="ts">
  import ConfirmDialog from './ConfirmDialog.svelte';
  import { Button } from '$lib/components/ui/button';
  import { Input } from '$lib/components/ui/input';
  import { ApiError, ValidationError } from '$lib/api/errors';
  import type { Category } from '$lib/api/categories';

  type Props = {
    category: Category;
    onrename: (name: string) => Promise<void>;
    ondelete: () => Promise<void>;
  };
  let { category, onrename, ondelete }: Props = $props();

  let editing = $state(false);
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
    renameError = '';
    editing = true;
  }

  function cancelEdit() {
    editing = false;
    renameError = '';
  }

  async function handleRename(event: SubmitEvent) {
    event.preventDefault();
    renameError = '';
    saving = true;
    try {
      await onrename(editName.trim());
      editing = false;
    } catch (e) {
      if (e instanceof ValidationError) {
        renameError = e.fields.name ?? 'Некорректное название';
      } else if (e instanceof ApiError && e.status === 409) {
        renameError = 'Категория с таким названием уже есть';
      } else {
        renameError = 'Не удалось переименовать категорию';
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
  <form class="flex flex-wrap items-center gap-2" onsubmit={handleRename}>
    <Input
      class="flex-1"
      name="name"
      aria-label="Название категории"
      bind:value={editName}
      bind:ref={editInput}
      onkeydown={(e) => e.key === 'Escape' && cancelEdit()}
    />
    <Button type="submit" size="sm" disabled={saving}>Сохранить</Button>
    <Button type="button" variant="ghost" size="sm" onclick={cancelEdit}>
      Отмена
    </Button>
  </form>
  {#if renameError}
    <p role="alert" class="text-destructive mt-1 text-sm">{renameError}</p>
  {/if}
{:else}
  <div class="flex items-center justify-between gap-2">
    <span>{category.name}</span>
    <div class="flex gap-1">
      <Button variant="ghost" size="sm" onclick={startEdit}>
        Переименовать
      </Button>
      <Button
        variant="ghost"
        size="sm"
        class="text-destructive"
        onclick={askDelete}
      >
        Удалить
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
