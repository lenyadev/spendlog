<script lang="ts">
	import { slide } from 'svelte/transition';

	type Props = { id: string; message?: string };
	let { id, message = '' }: Props = $props();
</script>

{#if message}
	<p transition:slide={{ duration: 180 }} {id} class="text-destructive text-sm">{message}</p>
{/if}
