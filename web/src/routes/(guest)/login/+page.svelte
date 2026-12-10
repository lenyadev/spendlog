<script lang="ts">
	import FormField from '#components/FormField.svelte';
	import Alert from '#components/Alert.svelte';
	import * as Card from '#lib/components/ui/card/index.js';
	import { Button } from '#lib/components/ui/button/index.js';
	import { ApiError, ValidationError } from '#lib/api/errors.js';
	import { login } from '#lib/api/auth.js';
	import { goto } from '$app/navigation';
	import { resolve } from '$app/paths';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();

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
			await login(email, password);
			await goto(resolve('/(protected)/dashboard'), { replace: true });
		} catch (e) {
			if (e instanceof ValidationError) {
				fieldErrors = e.fields;
			} else if (e instanceof ApiError && e.status === 401) {
				formError = 'Неверный email или пароль';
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

<svelte:head>
	<title>Вход · Spendlog</title>
</svelte:head>

<div class="flex min-h-svh items-center justify-center p-4">
	<Card.Root class="w-full max-w-sm">
		<Card.Header>
			<h1 class="text-2xl leading-none font-semibold tracking-tight">Вход</h1>
			<Card.Description>Войдите, чтобы продолжить</Card.Description>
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
				<Button type="submit" disabled={submitting} class="w-full">
					{submitting ? 'Вход...' : 'Войти'}
				</Button>
			</form>
		</Card.Content>
		{#if data.registrationEnabled}
			<Card.Footer class="text-muted-foreground text-sm">
				Нет аккаунта?&nbsp;<a
					href={resolve('/(guest)/register')}
					class="text-primary hover:underline"
				>
					Зарегистрироваться
				</a>
			</Card.Footer>
		{/if}
	</Card.Root>
</div>
