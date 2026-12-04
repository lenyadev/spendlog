<script lang="ts">
	import type { Snippet } from 'svelte';

	type Props = {
		title: string;
		subtitle?: string;
		actions?: Snippet;
	};

	let { title, subtitle = '', actions }: Props = $props();
</script>

<header class="flex flex-wrap items-end justify-between gap-x-4 gap-y-3">
	<div class="min-w-0">
		<h1 class="text-2xl font-semibold tracking-tight sm:text-3xl">{title}</h1>
		{#if subtitle}
			<p class="text-muted-foreground mt-1 text-sm sm:text-base">{subtitle}</p>
		{/if}
	</div>
	{#if actions}
		<div class="flex shrink-0 items-center gap-2">
			{@render actions()}
		</div>
	{/if}
</header>
