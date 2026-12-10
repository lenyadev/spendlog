<script lang="ts">
	import FormField from '#components/FormField.svelte';
	import Alert from '#components/Alert.svelte';
	import * as Card from '#lib/components/ui/card/index.js';
	import { Button } from '#lib/components/ui/button/index.js';
	import { ApiError, ValidationError } from '#lib/api/errors.js';
	import { register } from '#lib/api/auth.js';
	import { toast } from 'svelte-sonner';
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
			await register(email, password);
			await goto(resolve('/(guest)/login'), { replace: true });
		} catch (e) {
			if (e instanceof ValidationError) {
				fieldErrors = e.fields;
			} else if (e instanceof ApiError && e.status === 403) {
				toast.error(e.message);
				formError = e.message;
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

<svelte:head>
	<title>Регистрация · Spendlog</title>
</svelte:head>
<div class="flex min-h-svh items-center justify-center p-4">
	<Card.Root class="w-full max-w-sm">
		<Card.Header>
			<h1 class="text-2xl leading-none font-semibold tracking-tight">Регистрация</h1>
			<Card.Description>
				{data.registrationEnabled
					? 'Создайте аккаунт за минуту'
					: 'Создание новых аккаунтов временно недоступно'}
			</Card.Description>
		</Card.Header>
		<Card.Content>
			{#if data.registrationEnabled}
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
			{:else}
				<p class="text-muted-foreground text-sm">Регистрация отключена</p>
			{/if}
		</Card.Content>
		<Card.Footer class="text-muted-foreground text-sm">
			Уже есть аккаунт?&nbsp;<a
				href={resolve('/(guest)/login')}
				class="text-primary hover:underline"
			>
				Войти
			</a>
		</Card.Footer>
	</Card.Root>
</div>
