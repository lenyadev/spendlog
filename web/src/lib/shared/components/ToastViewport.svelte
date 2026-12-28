<script lang="ts">
	import { fly } from 'svelte/transition';
	import { flip } from 'svelte/animate';
	import { cubicOut } from 'svelte/easing';
	import { CheckCircle2, AlertCircle, Info, X } from '@lucide/svelte';
	import { toast } from '#lib/shared/state/toast.svelte.js';
</script>

<div
	aria-live="polite"
	class="pointer-events-none fixed right-4 bottom-22 left-4 z-50 flex w-full max-w-sm flex-col gap-2.5 md:right-6 md:bottom-6 md:left-auto"
>
	{#each toast.items as item (item.id)}
		<div
			animate:flip={{ duration: 220, easing: cubicOut }}
			in:fly={{ y: 20, opacity: 0, duration: 260, easing: cubicOut }}
			out:fly={{ x: 24, opacity: 0, duration: 200, easing: cubicOut }}
			class="apple-glass-popover pointer-events-auto flex items-center gap-3 rounded-2xl px-4 py-3.5 text-[15px] font-medium text-foreground"
		>
			{#if item.tone === 'success'}
				<div
					class="flex size-8 shrink-0 items-center justify-center rounded-full bg-primary/15 text-success"
				>
					<CheckCircle2 class="size-4.5" />
				</div>
			{:else if item.tone === 'error'}
				<div
					class="flex size-8 shrink-0 items-center justify-center rounded-full bg-destructive/15 text-expense"
				>
					<AlertCircle class="size-4.5" />
				</div>
			{:else}
				<div
					class="flex size-8 shrink-0 items-center justify-center rounded-full bg-secondary/80 text-foreground"
				>
					<Info class="size-4.5" />
				</div>
			{/if}

			<p class="min-w-0 flex-1 leading-snug">{item.message}</p>

			<button
				type="button"
				aria-label="Закрыть уведомление"
				onclick={() => toast.dismiss(item.id)}
				class="rounded-lg p-1 text-muted-foreground transition-colors hover:bg-foreground/8 hover:text-foreground"
			>
				<X class="size-4" />
			</button>
		</div>
	{/each}
</div>
