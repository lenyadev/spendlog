<script lang="ts">
  import { onMount } from 'svelte';
  import { LoaderCircle } from '@lucide/svelte';
  import Alert from '$components/Alert.svelte';
  import CategoryForm from '$components/CategoryForm.svelte';
  import CategoryRow from '$components/CategoryRow.svelte';
  import * as Card from '$lib/components/ui/card';
  import {
    listCategories,
    createCategory,
    renameCategory,
    deleteCategory,
    type Category,
  } from '$lib/api/categories';
  import { ApiError } from '$lib/api/errors';

  let categories = $state<Category[]>([]);
  let loading = $state(true);
  let error = $state('');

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

  async function create(name: string) {
    const created = await createCategory(name);
    categories = [...categories, created];
  }

  async function rename(id: number, name: string) {
    const updated = await renameCategory(id, name);
    categories = categories.map((c) => (c.id === updated.id ? updated : c));
  }

  async function remove(id: number) {
    try {
      await deleteCategory(id);
    } catch (e) {
      // уже удалена в другой вкладке: для списка это то же самое
      if (!(e instanceof ApiError && e.status === 404)) throw e;
    }
    categories = categories.filter((c) => c.id !== id);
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
      <LoaderCircle class="text-primary size-5 animate-spin" />
    {:else if categories.length === 0 && !error}
      <p class="text-muted-foreground">Категорий пока нет</p>
    {:else}
      <ul class="divide-y">
        {#each categories as category (category.id)}
          <li class="py-3">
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
