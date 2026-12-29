<script lang="ts">
	import { Check, Copy, Link, RefreshCw, Send, Unlink } from '@lucide/svelte';
	import { Button } from '#lib/shared/ui/button/index.js';
	import { toast } from '#lib/shared/state/toast.svelte.js';
	import type { SettingsState } from '../settings.svelte.js';

	interface Props {
		state: SettingsState;
	}

	let { state: st }: Props = $props();

	let generating = $state(false);
	let unlinking = $state(false);
	let copied = $state(false);

	async function handleGenerate() {
		generating = true;
		try {
			await st.generateTelegramCode();
		} finally {
			generating = false;
		}
	}

	async function handleUnlink() {
		unlinking = true;
		try {
			await st.unlinkTelegram();
		} finally {
			unlinking = false;
		}
	}

	async function copyCommand() {
		if (!st.telegramCode) return;
		await navigator.clipboard.writeText(`/link ${st.telegramCode.code}`);
		copied = true;
		toast.success('Команда скопирована');
		setTimeout(() => (copied = false), 2000);
	}

	const expiresTime = $derived(
		st.telegramCode
			? new Date(st.telegramCode.expires_at).toLocaleTimeString('ru-RU', {
					hour: '2-digit',
					minute: '2-digit'
				})
			: ''
	);
</script>

<div class="apple-glass flex flex-col gap-5 rounded-2xl p-7">
	<div class="flex flex-wrap items-start justify-between gap-4">
		<div class="flex items-start gap-3.5">
			<div
				class="flex size-11 shrink-0 items-center justify-center rounded-xl border border-foreground/10 bg-background/45 text-foreground"
			>
				<Send class="size-5" />
			</div>
			<div>
				<div class="flex items-center gap-2.5">
					<h2 class="text-xl font-bold tracking-tight text-foreground">Telegram-бот</h2>
					{#if st.telegramStatus.linked}
						<span
							class="rounded-full bg-success/15 px-2.5 py-0.5 text-xs font-semibold text-success"
						>
							Подключён
						</span>
					{:else}
						<span
							class="rounded-full bg-foreground/8 px-2.5 py-0.5 text-xs font-medium text-muted-foreground"
						>
							Не подключён
						</span>
					{/if}
				</div>
				<p class="mt-1 text-[15px] text-muted-foreground">
					{#if st.telegramStatus.linked}
						Привязан аккаунт
						<span class="font-semibold text-foreground">
							{st.telegramStatus.username ? `@${st.telegramStatus.username}` : 'Telegram'}
						</span>
						— отправляйте траты в чат и получайте еженедельные сводки
					{:else}
						Добавляйте расходы сообщением «Кофе 250» и получайте сводку за неделю
					{/if}
				</p>
			</div>
		</div>

		{#if st.telegramStatus.linked}
			<Button
				variant="ghost"
				disabled={unlinking}
				onclick={handleUnlink}
				class="h-11 gap-2 rounded-xl border border-destructive/25 bg-destructive/10 px-5 text-[15px] font-semibold text-destructive hover:bg-destructive/20"
			>
				<Unlink class="size-4.5" />
				<span>{unlinking ? 'Отвязка…' : 'Отвязать'}</span>
			</Button>
		{:else}
			<Button
				disabled={generating}
				onclick={handleGenerate}
				class="h-11 gap-2 rounded-xl px-5 text-[15px] font-semibold text-white"
			>
				{#if st.telegramCode}
					<RefreshCw class="size-4" />
					<span>{generating ? 'Генерация…' : 'Новый код'}</span>
				{:else}
					<Link class="size-4.5" />
					<span>{generating ? 'Генерация…' : 'Подключить'}</span>
				{/if}
			</Button>
		{/if}
	</div>

	{#if !st.telegramStatus.linked && st.telegramCode}
		<div
			class="flex flex-col justify-between gap-4 rounded-xl border border-foreground/10 bg-background/45 p-4 sm:flex-row sm:items-center"
		>
			<div class="flex flex-col gap-1">
				<span class="text-sm text-muted-foreground">
					Отправьте боту команду (код действует до {expiresTime}):
				</span>
				<code class="font-mono text-lg font-bold tracking-wider text-foreground">
					/link {st.telegramCode.code}
				</code>
			</div>

			<Button
				variant="ghost"
				onclick={copyCommand}
				class="h-10 gap-2 rounded-xl border border-foreground/10 bg-background/60 px-4 text-sm font-semibold"
			>
				{#if copied}
					<Check class="size-4 text-success" />
					<span>Скопировано</span>
				{:else}
					<Copy class="size-4" />
					<span>Скопировать</span>
				{/if}
			</Button>
		</div>
	{/if}
</div>
