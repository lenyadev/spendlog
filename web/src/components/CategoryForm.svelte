<script lang="ts">
  import FormField from "./FormField.svelte";
  import Alert from "./Alert.svelte";
  import { ApiError, ValidationError } from "$lib/api/errors";

  type Props = { oncreate: (name: string) => Promise<void> };
  let { oncreate }: Props = $props();

  let name = $state("");
  let busy = $state(false);
  let formError = $state("");
  let fieldErrors = $state<Record<string, string>>({});

  async function handleSubmit(event: SubmitEvent) {
    event.preventDefault();
    formError = "";
    fieldErrors = {};
    busy = true;
    try {
      await oncreate(name.trim());
      name = "";
    } catch (e) {
      if (e instanceof ValidationError) {
        fieldErrors = e.fields;
      } else if (e instanceof ApiError && e.status === 409) {
        formError = "Категория с таким названием уже есть";
      } else {
        formError = "Не удалось создать категорию";
      }
    } finally {
      busy = false;
    }
  }
</script>

<form class="flex items-end gap-2" onsubmit={handleSubmit}>
  <div class="flex-1">
    <FormField
      label="Новая категория"
      name="name"
      bind:value={name}
      error={fieldErrors.name}
    />
  </div>
  <button class="btn btn-primary mb-1" disabled={busy}>
    {busy ? "Добавление..." : "Добавить"}
  </button>
</form>
<Alert message={formError} />
