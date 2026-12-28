<script lang="ts">
	import { onMount } from 'svelte';
	import { page } from '$app/state';
	import AppSidebar from '#lib/shared/layout/AppSidebar.svelte';
	import ToastViewport from '#lib/shared/components/ToastViewport.svelte';
	import ScreenSkeleton from '#lib/shared/components/ScreenSkeleton.svelte';
	import { createAppState } from '#lib/shared/state/app.svelte.js';

	let { children } = $props();
	const app = createAppState();

	onMount(() => {
		void app.loadAll();
	});
</script>

<div class="relative flex min-h-screen">
	<div class="pointer-events-none fixed inset-0 -z-10 overflow-hidden bg-background">
		<div class="absolute -top-32 left-1/4 size-112 rounded-full bg-primary/10 blur-3xl"></div>
		<div class="absolute right-1/6 bottom-0 size-96 rounded-full bg-sky-400/10 blur-3xl"></div>
	</div>

	<AppSidebar />

	<main class="min-w-0 flex-1 px-10 py-8">
		<div class="mx-auto max-w-350">
			{#if app.ready}
				{#key page.url.pathname}
					<div class="apple-page-enter">
						{@render children()}
					</div>
				{/key}
			{:else}
				<ScreenSkeleton variant="dashboard" />
			{/if}
		</div>
	</main>

	<ToastViewport />
</div>
