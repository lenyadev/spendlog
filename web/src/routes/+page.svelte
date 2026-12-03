<script lang="ts">
	import { accessToken } from '#lib/stores/auth.js';
	import Dashboard from './(protected)/dashboard/+page.svelte';
	import Landing from './(guest)/landing/+page.svelte';
</script>

{#if $accessToken}
	<Dashboard />
{:else}
	<Landing />
{/if}
