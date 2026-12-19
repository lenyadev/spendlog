<script module lang="ts">
	import type { Component } from 'svelte';
	import type { resolve } from '$app/paths';

	export type NavItem = {
		href: ReturnType<typeof resolve>;
		label: string;
		icon: Component<{ class?: string }>;
	};
</script>

<script lang="ts">
	import { page } from '$app/state';

	let { items }: { items: NavItem[] } = $props();

	const isActive = (href: string) => page.url.pathname.startsWith(href);
</script>

<nav
	aria-label="Нижнее меню"
	class="fixed inset-x-0 bottom-0 z-20 flex border-t bg-card pb-[env(safe-area-inset-bottom)] select-none md:hidden"
>
	{#each items as item (item.href)}
		<!-- eslint-disable-next-line svelte/no-navigation-without-resolve -->
		<a
			href={item.href}
			aria-current={isActive(item.href) ? 'page' : undefined}
			class="flex min-h-13 flex-1 flex-col items-center justify-center gap-0.5 px-0.5 text-[10px] leading-tight font-medium transition-colors {isActive(
				item.href
			)
				? 'text-primary'
				: 'text-muted-foreground hover:text-foreground'}"
		>
			<item.icon class="size-5 shrink-0" />
			<span class="max-w-full truncate">{item.label}</span>
		</a>
	{/each}
</nav>
