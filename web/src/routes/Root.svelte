<script lang="ts">
  import { accessToken } from '$lib/stores/auth';
  import Home from './Home.svelte';
  import Landing from './Landing.svelte';
</script>

{#if $accessToken}
  <Home />
{:else}
  <Landing />
{/if}
