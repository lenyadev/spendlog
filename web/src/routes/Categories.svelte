<script lang="ts">
  import { onMount } from "svelte";
  import Alert from "$components/Alert.svelte";
  import FormField from "$components/FormField.svelte";

  import {
    listCategories,
    createCategory,
    renameCategory,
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

  let editingId = $state<number | null>(null);
  let editName = $state("");
  let renameError = $state("");
  let saving = $state(false);

  function startEdit(category: Category) {
    editingId = category.id;
    editName = category.name;
    renameError = "";
  }

  function cancelEdit() {
    editingId = null;
    renameError = "";
  }

  async function handleRename(event: SubmitEvent) {
    event.preventDefault();
    if (editingId === null) return;
    const id = editingId;
    renameError = "";
    saving = true;
    try {
      const updated = await renameCategory(id, editName.trim());
      categories = categories.map((c) => (c.id == updated.id ? updated : c));
      editingId = null;
    } catch (e) {
      if (e instanceof ValidationError) {
        renameError = e.fields.name ?? "Некорректное название";
      } else if (e instanceof ApiError && e.status === 409) {
        renameError = "Категория с таким названием уже есть";
      } else {
        renameError = "Не удалось переименовать категорию";
      }
    } finally {
      saving = false;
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
          <li class="py-3">
            {#if editingId === category.id}
              <form
                class="flex flex-wrap items-center gap-2"
                onsubmit={handleRename}
              >
                <input
                  class="input flex-1"
                  name="name"
                  bind:value={editName}
                  onkeydown={(e) => e.key === "Escape" && cancelEdit()}
                />
                <button class="btn btn-primary btn-sm" disabled={saving}
                  >Сохранить</button
                >
                <button
                  type="button"
                  class="btn btn-ghost btn-sm"
                  onclick={cancelEdit}>Отмена</button
                >
                {#if renameError}
                  <p class="text-error w-full text-sm">{renameError}</p>
                {/if}
              </form>
            {:else}
              <div class="flex items-center justify-between gap-2">
                <span>{category.name}</span>
                <button
                  class="btn btn-ghost btn-sm"
                  onclick={() => startEdit(category)}
                >
                  Переименовать
                </button>
              </div>
            {/if}
          </li>
        {/each}
      </ul>
    {/if}
  </div>
</div>
