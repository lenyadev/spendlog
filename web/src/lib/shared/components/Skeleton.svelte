<script lang="ts">
	interface Props {
		class?: string;
	}

	let { class: className = '' }: Props = $props();
</script>

<div aria-hidden="true" class={['animate-pulse rounded-xl bg-foreground/8', className]}></div>
