<script lang="ts">
  import Alert from './Alert.svelte';
  import { Button } from '$lib/components/ui/button';
  import { Input } from '$lib/components/ui/input';
  import { ApiError, ValidationError } from '$lib/api/errors';
  import FieldError from './FieldError.svelte';

  type Props = { oncreate: (name: string) => Promise<void> };
  let { oncreate }: Props = $props();

  let name = $state('');
  let busy = $state(false);
  let formError = $state('');
  let fieldErrors = $state<Record<string, string>>({});

  async function handleSubmit(event: SubmitEvent) {
    event.preventDefault();
    formError = '';
    fieldErrors = {};
    busy = true;
    try {
      await oncreate(name.trim());
      name = '';
    } catch (e) {
      if (e instanceof ValidationError) {
        fieldErrors = e.fields;
      } else if (e instanceof ApiError && e.status === 409) {
        formError = 'Категория с таким названием уже есть';
      } else {
        formError = 'Не удалось создать категорию';
      }
    } finally {
      busy = false;
    }
  }
</script>

<form class="grid gap-2" onsubmit={handleSubmit}>
  <div class="flex items-start gap-2">
    <div class="grid flex-1 gap-1">
      <Input
        name="name"
        placeholder="Новая категория"
        aria-label="Название новой категории"
        aria-invalid={!!fieldErrors.name}
        bind:value={name}
        aria-describedby={fieldErrors.name ? 'category-name-error' : undefined}
      />
      <FieldError id="category-name-error" message={fieldErrors.name} />
    </div>
    <Button type="submit" disabled={busy}>
      {busy ? 'Добавление...' : 'Добавить'}
    </Button>
  </div>
  <Alert message={formError} />
</form>
