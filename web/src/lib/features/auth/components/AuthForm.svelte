<script lang="ts">
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { toggleMode, mode as themeMode } from 'mode-watcher';
	import { Mail, Lock, Eye, EyeOff, Moon, Sun, ArrowRight } from '@lucide/svelte';
	import { api, type Schemas } from '#lib/api/client.js';
	import Logo from '#lib/shared/components/Logo.svelte';
	import { Button } from '#lib/shared/ui/button/index.js';
	import { Input } from '#lib/shared/ui/input/index.js';
	import { Label } from '#lib/shared/ui/label/index.js';
	import { toast } from '#lib/shared/state/toast.svelte.js';
	import { login, register } from '../session.js';

	let { mode }: { mode: 'login' | 'register' } = $props();
	const isRegister = $derived(mode === 'register');

	let email = $state('');
	let password = $state('');
	let showPassword = $state(false);
	let error = $state('');
	let pending = $state(false);
	let enabled = $state(true);

	const isDark = $derived(themeMode.current === 'dark');

	onMount(async () => {
		try {
			const status = await api<Schemas['RegistrationStatus']>('/auth/registration-status');
			enabled = status.enabled;
		} catch {
			error = 'Сервер недоступен';
		}
	});

	async function submit(event: SubmitEvent) {
		event.preventDefault();
		pending = true;
		error = '';
		try {
			await (isRegister ? register : login)(email, password);
			toast.success(isRegister ? 'Аккаунт создан' : 'Добро пожаловать!');
			await goto('/dashboard');
		} catch (e) {
			error = e instanceof Error ? e.message : 'Не получилось войти';
		} finally {
			pending = false;
		}
	}
</script>

<div
	class="relative flex min-h-dvh flex-col items-center justify-center overflow-hidden px-4 py-10"
>
	<!-- Фоновые цветовые блики для эффекта стекла -->
	<div class="pointer-events-none fixed inset-0 -z-10 overflow-hidden bg-background">
		<div
			class="absolute top-1/4 left-1/3 size-112 -translate-x-1/2 -translate-y-1/2 rounded-full bg-primary/14 blur-3xl"
		></div>
		<div class="absolute right-1/4 bottom-1/5 size-96 rounded-full bg-sky-400/12 blur-3xl"></div>
	</div>

	<!-- Переключатель темы в правом верхнем углу -->
	<button
		type="button"
		aria-label="Переключить тему"
		onclick={toggleMode}
		class="apple-glass-btn fixed top-6 right-6 flex size-10 items-center justify-center rounded-xl text-muted-foreground transition-colors hover:text-foreground"
	>
		{#if isDark}
			<Sun class="size-4.5" />
		{:else}
			<Moon class="size-4.5" />
		{/if}
	</button>

	<main class="apple-page-enter w-full max-w-md">
		<div class="apple-glass flex flex-col gap-6 rounded-2xl p-8">
			<!-- Логотип и заголовок -->
			<div class="flex flex-col items-center text-center">
				<Logo size="lg" />
				<h1 class="mt-5 text-2xl font-bold tracking-tight text-foreground">
					{isRegister ? 'Регистрация' : 'Вход в аккаунт'}
				</h1>
			</div>

			{#if isRegister && !enabled}
				<div
					class="rounded-xl border border-dashed border-border/70 bg-background/35 px-4 py-5 text-center text-[15px] text-muted-foreground"
				>
					Регистрация новых пользователей на этом сервере закрыта.
				</div>
			{:else}
				<form class="flex flex-col gap-4" onsubmit={submit}>
					<div class="flex flex-col gap-1.5">
						<Label for="auth-email" class="text-sm font-medium text-muted-foreground">Email</Label>
						<div class="relative">
							<Mail
								class="pointer-events-none absolute top-1/2 left-3.5 size-4.5 -translate-y-1/2 text-muted-foreground"
							/>
							<Input
								id="auth-email"
								type="email"
								placeholder="you@example.com"
								autocomplete="email"
								required
								bind:value={email}
								class="h-11 rounded-xl border-foreground/10 bg-background/45 pl-10.5 text-[15px]"
							/>
						</div>
					</div>

					<div class="flex flex-col gap-1.5">
						<Label for="auth-password" class="text-sm font-medium text-muted-foreground">
							Пароль
						</Label>
						<div class="relative">
							<Lock
								class="pointer-events-none absolute top-1/2 left-3.5 size-4.5 -translate-y-1/2 text-muted-foreground"
							/>
							<Input
								id="auth-password"
								type={showPassword ? 'text' : 'password'}
								placeholder="••••••••"
								autocomplete={isRegister ? 'new-password' : 'current-password'}
								required
								bind:value={password}
								class="h-11 rounded-xl border-foreground/10 bg-background/45 pr-10.5 pl-10.5 text-[15px]"
							/>
							<button
								type="button"
								aria-label={showPassword ? 'Скрыть пароль' : 'Показать пароль'}
								onclick={() => (showPassword = !showPassword)}
								class="absolute top-1/2 right-2.5 flex size-7 -translate-y-1/2 items-center justify-center rounded-lg text-muted-foreground transition-colors hover:bg-foreground/8 hover:text-foreground"
							>
								{#if showPassword}
									<EyeOff class="size-4" />
								{:else}
									<Eye class="size-4" />
								{/if}
							</button>
						</div>
					</div>

					{#if error}
						<p
							class="rounded-xl bg-destructive/15 px-3.5 py-2.5 text-sm font-medium text-destructive"
							role="alert"
						>
							{error}
						</p>
					{/if}

					<Button
						type="submit"
						disabled={pending}
						class="mt-1 h-11 w-full gap-2 rounded-xl text-[15px] font-semibold"
					>
						<span>
							{pending
								? isRegister
									? 'Создание…'
									: 'Вход…'
								: isRegister
									? 'Создать аккаунт'
									: 'Войти'}
						</span>
						{#if !pending}
							<ArrowRight class="size-4" />
						{/if}
					</Button>
				</form>
			{/if}

			<div class="border-t border-foreground/8 pt-4 text-center text-[15px] text-muted-foreground">
				{#if isRegister}
					Уже есть аккаунт?
					<a href="/login" class="ml-1 font-semibold text-primary hover:underline">Войти</a>
				{:else if enabled}
					Нет аккаунта?
					<a href="/register" class="ml-1 font-semibold text-primary hover:underline">
						Зарегистрироваться
					</a>
				{/if}
			</div>
		</div>
	</main>
</div>
