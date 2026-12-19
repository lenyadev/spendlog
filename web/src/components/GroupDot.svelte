<script lang="ts">
	import type { CategoryGroup } from '#lib/api/categories.js';
	import { CATEGORY_GROUP_MAP } from '#lib/constants/categoryGroups.js';

	let { group, class: cls = '' }: { group: CategoryGroup | null | undefined; class?: string } =
		$props();

	const dotClass = $derived(group ? CATEGORY_GROUP_MAP[group].dotClass : 'bg-muted-foreground/40');
</script>

<span class="size-2 shrink-0 rounded-full {dotClass} {cls}" aria-hidden="true"></span>
