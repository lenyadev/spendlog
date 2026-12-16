<script lang="ts">
	import type { CategoryIcon } from '#lib/api/categories.js';
	import { getCategoryIconMeta } from '#lib/constants/categoryIcons.js';

	type Props = {
		icon?: CategoryIcon | null;
		size?: 'sm' | 'md' | 'lg';
		plain?: boolean;
		class?: string;
	};

	let { icon = null, size = 'md', plain = false, class: className = '' }: Props = $props();

	const meta = $derived(getCategoryIconMeta(icon));
	const IconComponent = $derived(meta.icon);

	const boxClasses = {
		sm: 'size-6 rounded-md',
		md: 'size-8 rounded-lg',
		lg: 'size-10 rounded-lg'
	} as const;

	const iconSizes = {
		sm: 'size-3.5',
		md: 'size-4',
		lg: 'size-5'
	} as const;
</script>

{#if plain}
	<IconComponent
		class="{iconSizes[size]} shrink-0 {icon
			? 'text-foreground'
			: 'text-muted-foreground'} {className}"
		aria-hidden="true"
	/>
{:else}
	<span
		class="inline-flex shrink-0 items-center justify-center {boxClasses[size]} {icon
			? 'bg-primary/10 text-primary'
			: 'bg-muted text-muted-foreground'} {className}"
		title={meta.label}
		aria-hidden="true"
	>
		<IconComponent class={iconSizes[size]} />
	</span>
{/if}
