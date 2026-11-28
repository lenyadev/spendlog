<script lang="ts">
  import { onMount } from "svelte";
  import Alert from "$components/Alert.svelte";
  import { listCategories, type Category } from "$lib/api/categories";

  let categories = $state<Category[]>([]);
  let loading = $state(true);
  let error = $state("");

  async function load() {
    loading = true;
    error = "";
    try {
      categories = await listCategories();
    } catch {
      error = "Не удалось загрузить категории";
    } finally {
      loading = false;
    }
  }

  onMount(load);
</script>

<div class="card bg-base-100 shadow-sm">
  <div class="card-body">
    <h2 class="card-title">Категории</h2>
    <Alert message={error} />

    {#if loading}
      <span class="loading loading-spinner text-primary"></span>
    {:else if categories.length === 0 && !error}
      <p class="text-base-content/60">Категорий пока нет</p>
    {:else}
      <ul class="divide-base-300 divide-y">
        {#each categories as category (category.id)}
          <li class="py-3">{category.name}</li>
        {/each}
      </ul>
    {/if}
  </div>
</div>
