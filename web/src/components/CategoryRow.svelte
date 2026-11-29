<script lang="ts">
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

  let mode = $state<'view' | 'edit' | 'confirm'>('view');
  let editName = $state('');
  let error = $state('');
  let busy = $state(false);
  let editInput = $state<HTMLInputElement | null>(null);
  $effect(() => {
    if (mode === 'edit') editInput?.focus();
  });

  function startEdit() {
    editName = category.name;
    error = '';
    mode = 'edit';
  }

  function cancel() {
    mode = 'view';
    error = '';
  }

  async function handleRename(event: SubmitEvent) {
    event.preventDefault();
    error = '';
    busy = true;
    try {
      await onrename(editName.trim());
      mode = 'view';
    } catch (e) {
      if (e instanceof ValidationError) {
        error = e.fields.name ?? 'Некорректное название';
      } else if (e instanceof ApiError && e.status === 409) {
        error = 'Категория с таким названием уже есть';
      } else {
        error = 'Не удалось переименовать категорию';
      }
    } finally {
      busy = false;
    }
  }

  async function handleDelete() {
    error = '';
    busy = true;
    try {
      await ondelete();
    } catch (e) {
      if (e instanceof ApiError && e.status === 409) {
        error =
          'Нельзя удалить: в категории есть операции. Сначала удалите их или перенесите в другую категорию';
      } else {
        error = 'Не удалось удалить категорию';
      }
    } finally {
      busy = false;
    }
  }
</script>

{#if mode === 'edit'}
  <form class="flex flex-wrap items-center gap-2" onsubmit={handleRename}>
    <Input
      class="flex-1"
      name="name"
      aria-label="Название категории"
      bind:value={editName}
      bind:ref={editInput}
      onkeydown={(e) => e.key === 'Escape' && cancel()}
    />
    <Button type="submit" size="sm" disabled={busy}>Сохранить</Button>
    <Button type="button" variant="ghost" size="sm" onclick={cancel}>
      Отмена
    </Button>
  </form>
{:else}
  <div class="flex items-center justify-between gap-2">
    <span>{category.name}</span>
    {#if mode === 'confirm'}
      <div class="flex items-center gap-2">
        <span class="text-sm">Удалить?</span>
        <Button
          variant="destructive"
          size="sm"
          onclick={handleDelete}
          disabled={busy}
        >
          Да
        </Button>
        <Button variant="ghost" size="sm" onclick={cancel}>Нет</Button>
      </div>
    {:else}
      <div class="flex gap-1">
        <Button variant="ghost" size="sm" onclick={startEdit}>
          Переименовать
        </Button>
        <Button
          variant="ghost"
          size="sm"
          class="text-destructive"
          onclick={() => (mode = 'confirm')}
        >
          Удалить
        </Button>
      </div>
    {/if}
  </div>
{/if}
{#if error}
  <p role="alert" class="text-destructive mt-1 text-sm">{error}</p>
{/if}
