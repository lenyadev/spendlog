<script lang="ts">
  import { onMount } from 'svelte';
  import Alert from '$components/Alert.svelte';
  import CategoryForm from '$components/CategoryForm.svelte';
  import CategoryRow from '$components/CategoryRow.svelte';
  import * as Card from '$lib/components/ui/card';
  import {
    listCategories,
    createCategory,
    renameCategory,
    deleteCategory,
    createDefaultCategories,
    type Category,
  } from '$lib/api/categories';
  import { ApiError } from '$lib/api/errors';
  import { LayoutGrid } from '@lucide/svelte';
  import EmptyState from '$components/EmptyState.svelte';
  import ListSkeleton from '$components/ListSkeleton.svelte';
  import { toast } from 'svelte-sonner';
  import { flip } from 'svelte/animate';
  import { slide } from 'svelte/transition';
  import { dur } from '$lib/motion';
  import { Button } from '$lib/components/ui/button';
  import { defaultCategories } from '$lib/starterCategories';

  let categories = $state<Category[]>([]);
  let loading = $state(true);
  let error = $state('');
  let seeding = $state(false);

  async function load() {
    loading = true;
    error = '';
    try {
      categories = await listCategories();
    } catch {
      error = 'Не удалось загрузить категории';
    } finally {
      loading = false;
    }
  }

  async function seedDefaultCategories() {
    seeding = true;
    const total = defaultCategories.length;
    const beforeIds = new Set(categories.map((c) => c.id));

    try {
      await createDefaultCategories(defaultCategories);
      await load();
      const created = categories.filter((c) => !beforeIds.has(c.id)).length;
      toast.success(`Добавлено ${created} из ${total}`);
    } catch {
      await load();
      const created = categories.filter((c) => !beforeIds.has(c.id)).length;
      toast.error(`Добавлено ${created} из ${total}, остальное не удалось`);
    } finally {
      seeding = false;
    }
  }

  async function create(name: string) {
    const created = await createCategory(name);
    categories = [...categories, created];
    toast.success('Категория добавлена');
  }

  async function rename(id: number, name: string) {
    const updated = await renameCategory(id, name);
    categories = categories.map((c) => (c.id === updated.id ? updated : c));
    toast.success('Категория переименована');
  }

  async function remove(id: number) {
    try {
      await deleteCategory(id);
    } catch (e) {
      if (!(e instanceof ApiError && e.status === 404)) throw e;
    }
    categories = categories.filter((c) => c.id !== id);
    toast.success('Категория удалена');
  }
  onMount(load);
</script>

<Card.Root>
  <Card.Header>
    <Card.Title>Категории</Card.Title>
  </Card.Header>
  <Card.Content class="grid gap-4">
    <Alert message={error} />
    <CategoryForm oncreate={create} />

    {#if loading}
      <ListSkeleton rows={4} />
    {:else if categories.length === 0 && !error}
      <EmptyState
        icon={LayoutGrid}
        title="Категорий пока нет"
        description="Создайте первую в поле выше, например «Продукты» или «Транспорт»"
      >
        <Button
          onclick={seedDefaultCategories}
          disabled={seeding}
          variant="secondary"
        >
          {seeding ? 'Добавление...' : 'Создать категории по умолчанию'}
        </Button>
      </EmptyState>
    {:else}
      <ul class="divide-y">
        {#each categories as category (category.id)}
          <li
            class="py-3"
            animate:flip={{ duration: dur(200) }}
            transition:slide={{ duration: dur(200) }}
          >
            <CategoryRow
              {category}
              onrename={(name) => rename(category.id, name)}
              ondelete={() => remove(category.id)}
            />
          </li>
        {/each}
      </ul>
    {/if}
  </Card.Content>
</Card.Root>
