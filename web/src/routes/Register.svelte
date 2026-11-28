<script lang="ts">
    import FormField from "$components/FormField.svelte";
    import Alert from "$components/Alert.svelte";
    import { request } from "$lib/api/client";
    import { ApiError, ValidationError } from "$lib/api/errors";
    import { navigate } from "../router";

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
            await request('POST', '/auth/register', { email, password });
            navigate('/login');
        } catch (e) {
            if (e instanceof ValidationError) {
                fieldErrors = e.fields;
            } else if (e instanceof ApiError && e.status == 409) {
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

<div class="card bg-base-100 mx-auto max-w-sm shadow-sm">
    <form class="card-body gap-2" onsubmit={handleSubmit}>
        <h2 class="card-title">Регистрация</h2>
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
        <button class="btn btn-primary mt-2" disabled={submitting}>
            {submitting ? 'Отправка...' : 'Зарегистрироваться'}
        </button>
    </form>
</div>