<script lang="ts">
	import type { CategoryGroup } from '#lib/api/categories.js';
	import { CATEGORY_GROUP_MAP } from '#lib/constants/categoryGroups.js';

	let { group }: { group: CategoryGroup | null | undefined } = $props();
</script>

{#if group}
	<span class="size-1.5 shrink-0 rounded-full {CATEGORY_GROUP_MAP[group].dotClass}"></span>
{/if}
