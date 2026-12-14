<script lang="ts">
	import type { Snippet } from 'svelte';
	import type { Wallet } from '@lucide/svelte';

	type Props = {
		icon: typeof Wallet;
		title: string;
		description?: string;
		children?: Snippet;
	};
	let { icon: Icon, title, description = '', children }: Props = $props();
</script>

<div class="flex flex-col items-center gap-3 py-8 text-center">
	<div class="flex size-12 items-center justify-center rounded-lg bg-muted text-muted-foreground">
		<Icon class="size-6" aria-hidden="true" />
	</div>
	<div class="grid gap-1">
		<p class="font-medium">{title}</p>
		{#if description}
			<p class="max-w-sm text-sm text-muted-foreground">{description}</p>
		{/if}
	</div>
	{@render children?.()}
</div>
