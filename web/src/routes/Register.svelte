<script lang="ts">
  import FormField from '$components/FormField.svelte';
  import Alert from '$components/Alert.svelte';
  import * as Card from '$lib/components/ui/card';
  import { Button } from '$lib/components/ui/button';
  import { ApiError, ValidationError } from '$lib/api/errors';
  import { navigate } from '../router';
  import { register } from '$lib/api/auth';

  let email = $state('');
  let password = $state('');
  let fieldErrors = $state<Record<string, string>>({});
  let formError = $state('');
  let submitting = $state(false);

  async function handleSubmit(event: SubmitEvent) {
    event.preventDefault();
    fieldErrors = {};
    formError = '';
    submitting = true;
    try {
      await register(email, password);
      navigate('/login');
    } catch (e) {
      if (e instanceof ValidationError) {
        fieldErrors = e.fields;
      } else if (e instanceof ApiError && e.status === 409) {
        formError = 'Этот email уже зарегистрирован';
      } else if (e instanceof ApiError) {
        formError = e.message;
      } else {
        formError = 'Бэкенд недоступен';
      }
    } finally {
      submitting = false;
    }
  }
</script>

<div class="flex min-h-svh items-center justify-center p-4">
  <Card.Root class="w-full max-w-sm">
    <Card.Header>
      <Card.Title>Регистрация</Card.Title>
    </Card.Header>
    <Card.Content>
      <form class="grid gap-4" onsubmit={handleSubmit}>
        <Alert message={formError} />
        <FormField
          label="Email"
          name="email"
          type="email"
          autocomplete="email"
          bind:value={email}
          error={fieldErrors.email}
        />
        <FormField
          label="Пароль"
          name="password"
          type="password"
          autocomplete="new-password"
          bind:value={password}
          error={fieldErrors.password}
        />
        <Button type="submit" disabled={submitting} class="w-full">
          {submitting ? 'Отправка...' : 'Зарегистрироваться'}
        </Button>
      </form>
    </Card.Content>
    <Card.Footer class="text-muted-foreground text-sm">
      Уже есть аккаунт?&nbsp;<a
        href="/login"
        class="text-primary hover:underline"
      >
        Войти
      </a>
    </Card.Footer>
  </Card.Root>
</div>
