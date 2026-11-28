<script lang="ts">
  import { onMount } from "svelte";
  import Alert from "$components/Alert.svelte";
  import FormField from "$components/FormField.svelte";

  import {
    listCategories,
    createCategory,
    type Category,
  } from "$lib/api/categories";
  import { ApiError, ValidationError } from "$lib/api/errors";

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

  let newName = $state("");
  let creating = $state(false);
  let createError = $state("");
  let fieldErrors = $state<Record<string, string>>({});

  async function handleCreate(event: SubmitEvent) {
    event.preventDefault();
    createError = "";
    fieldErrors = {};
    creating = true;
    try {
      const created = await createCategory(newName.trim());
      categories = [...categories, created];
      newName = "";
    } catch (e) {
      if (e instanceof ValidationError) {
        fieldErrors = e.fields;
      } else if (e instanceof ApiError && e.status === 409) {
        createError = "Категория с таким названием уже есть";
      } else {
        createError = "Не удалось создать категорию";
      }
    } finally {
      creating = false;
    }
  }

  onMount(load);
</script>

<div class="card bg-base-100 shadow-sm">
  <div class="card-body">
    <h2 class="card-title">Категории</h2>
    <Alert message={error} />

    <form class="flex items-end gap-2" onsubmit={handleCreate}>
      <div class="flex-1">
        <FormField
          label="Новая категория"
          name="name"
          bind:value={newName}
          error={fieldErrors.name}
        />
      </div>
      <button class="btn btn-primary mb-1" disabled={creating}>
        {creating ? "Добавление..." : "Добавить"}
      </button>
    </form>
    <Alert message={createError} />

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
