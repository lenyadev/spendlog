<script lang="ts">
	import * as AlertUi from '#lib/components/ui/alert/index.js';
	import { slide } from 'svelte/transition';

	type Props = {
		message: string;
		kind?: 'error' | 'success' | 'warning';
	};

	let { message, kind = 'error' }: Props = $props();

	const styles = {
		error: '',
		success: 'border-success/40 bg-success/10 text-success',
		warning: 'border-warning/40 bg-warning/10 text-warning'
	};
</script>

{#if message}
	<AlertUi.Root variant={kind === 'error' ? 'destructive' : 'default'} class={styles[kind]}>
		<AlertUi.Description class={kind === 'error' ? '' : 'text-inherit'}>
			<p transition:slide={{ duration: 180 }}>{message}</p>
		</AlertUi.Description>
	</AlertUi.Root>
{/if}
