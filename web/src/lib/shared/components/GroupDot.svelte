<script lang="ts">
	import type { GroupKey } from '#lib/shared/utils/category-icons.js';
	import { groupLabels } from '#lib/shared/utils/category-icons.js';

	interface Props {
		group?: GroupKey | null;
		showLabel?: boolean;
		class?: string;
	}

	let { group, showLabel = false, class: className = '' }: Props = $props();

	const dotColors: Record<GroupKey, string> = {
		needs: 'bg-emerald-500',
		wants: 'bg-amber-400',
		future: 'bg-sky-400'
	};
</script>

<span class={['inline-flex items-center gap-2', className]}>
	<span
		aria-hidden="true"
		class={['size-2.5 shrink-0 rounded-full', group ? dotColors[group] : 'bg-muted-foreground/40']}
	></span>
	{#if showLabel && group}
		<span class="text-xs font-medium text-muted-foreground">{groupLabels[group].title}</span>
	{/if}
</span>
