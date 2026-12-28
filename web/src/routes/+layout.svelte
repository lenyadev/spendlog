<script lang="ts">
	import '../app.css';
	import '../glass.css';
	import { ModeWatcher } from 'mode-watcher';
	let { children } = $props();
</script>

<ModeWatcher defaultMode="dark" />
{@render children()}
