<script lang="ts">
	interface Props {
		size?: 'sm' | 'md' | 'lg';
		showText?: boolean;
		class?: string;
	}

	let { size = 'md', showText = true, class: className = '' }: Props = $props();

	const sizes = {
		sm: { icon: 'size-6', text: 'text-lg' },
		md: { icon: 'size-7', text: 'text-xl' },
		lg: { icon: 'size-9', text: 'text-2xl' }
	};
</script>

<span class={['inline-flex items-center gap-2.5 select-none', className]}>
	<svg
		xmlns="http://w3.org"
		viewBox="0 0 32 32"
		class={[sizes[size].icon, 'shrink-0']}
		aria-hidden="true"
	>
		<rect width="32" height="32" rx="9" class="fill-[#0b7a5b] dark:fill-success" />
		<g class="fill-white dark:fill-sidebar">
			<rect x="7" y="8.5" width="16" height="4.5" rx="2.25" />
			<rect x="9" y="14" width="16" height="4.5" rx="2.25" opacity="0.85" />
			<rect x="7" y="19.5" width="16" height="4.5" rx="2.25" opacity="0.7" />
		</g>
	</svg>

	{#if showText}
		<span class={[sizes[size].text, 'leading-none font-bold tracking-tight text-success']}>
			Spendlog
		</span>
	{/if}
</span>
