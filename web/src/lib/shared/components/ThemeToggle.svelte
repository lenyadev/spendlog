<script lang="ts">
	import { mode } from 'mode-watcher';
	import { Moon, Sun } from '@lucide/svelte';
	import { Switch } from '#lib/shared/ui/switch/index.js';
	import { toggleThemeSmooth } from '#lib/shared/utils/theme.js';

	interface Props {
		variant?: 'icon' | 'row';
		class?: string;
	}

	let { variant = 'icon', class: className = '' }: Props = $props();

	const isDark = $derived(mode.current === 'dark');
</script>

{#if variant === 'row'}
	<label
		class={[
			'flex w-full cursor-pointer items-center justify-between rounded-xl px-3.5 py-2.5 text-[15px] font-medium text-sidebar-foreground transition-colors select-none hover:bg-foreground/5 hover:text-foreground',
			className
		]}
	>
		<span class="flex items-center gap-3">
			<Moon class="size-4.5 text-muted-foreground" />
			<span>Тёмная тема</span>
		</span>

		<Switch checked={isDark} onCheckedChange={() => toggleThemeSmooth()} aria-label="Тёмная тема" />
	</label>
{:else}
	<button
		type="button"
		aria-label="Переключить тему"
		onclick={toggleThemeSmooth}
		class={[
			'apple-glass-btn flex size-10 items-center justify-center rounded-xl text-muted-foreground transition-colors hover:text-foreground',
			className
		]}
	>
		{#if isDark}
			<Sun class="size-4.5" />
		{:else}
			<Moon class="size-4.5" />
		{/if}
	</button>
{/if}
