<script lang="ts">
  import FormField from "../components/FormField.svelte";
  import Alert from "../components/Alert.svelte";
  import { request } from "$lib/api/client";
  import { ApiError, ValidationError } from "$lib/api/errors";
  import { accessToken } from "$lib/stores/auth";
  import { navigate } from "../router";
  import type { components } from "$lib/api/schema";

  type Token = components["schemas"]["Token"];

  let email = $state("");
  let password = $state("");
  let fieldErrors = $state<Record<string, string>>({});
  let formError = $state("");
  let submitting = $state(false);

  async function handleSubmit(event: SubmitEvent) {
    event.preventDefault();
    fieldErrors = {};
    formError = "";
    submitting = true;
    try {
      const form = new URLSearchParams({ username: email, password });
      const data = await request<Token>("POST", "/auth/login", form);
      accessToken.set(data.access_token);
      navigate("/");
    } catch (e) {
      if (e instanceof ValidationError) {
        fieldErrors = e.fields;
      } else if (e instanceof ApiError && e.status === 401) {
        formError = "Неверный email или пароль";
      } else if (e instanceof ApiError) {
        formError = e.message;
      } else {
        formError = "Бэкенд недоступен";
      }
    } finally {
      submitting = false;
    }
  }
</script>

<div class="card bg-base-100 mx-auto max-w-sm shadow-sm">
  <form class="card-body gap-2" onsubmit={handleSubmit}>
    <h2 class="card-title">Вход</h2>
    <Alert message={formError} />
    <FormField
      label="Email"
      name="email"
      type="email"
      autocomplete="email"
      bind:value={email}
      error={fieldErrors.username}
    />
    <FormField
      label="Пароль"
      name="password"
      type="password"
      autocomplete="current-password"
      bind:value={password}
      error={fieldErrors.password}
    />
    <button class="btn btn-primary mt-2" disabled={submitting}>
      {submitting ? "Вход..." : "Войти"}
    </button>
    <p class="text-sm">
      Нет аккаунта? <a href="/register" class="link link-primary"
        >Зарегистрироваться</a
      >
    </p>
  </form>
</div>
