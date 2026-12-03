<script lang="ts">
	import { Skeleton } from '#lib/components/ui/skeleton/index.js';

	type Props = { rows?: number };
	let { rows = 5 }: Props = $props();

	const indexes = $derived(Array.from({ length: rows }, (_, i) => i));
</script>

<div role="status" aria-label="Загрузка" class="grid gap-3">
	{#each indexes as i (i)}
		<Skeleton class="h-10 w-full" />
	{/each}
	<span class="sr-only">Загрузка...</span>
</div>
