<script lang="ts" module>
	const playedKeys = new Set<string>();
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { cubicOut } from 'svelte/easing';
	import { page } from '$app/state';
	import { money } from '#lib/shared/utils/format.js';

	interface Props {
		value: number;
		suffix?: string;
		key?: string;
	}

	let { value, suffix = '', key }: Props = $props();

	const storageKey = $derived(key ?? `${page.url.pathname}:${suffix}`);

	const tween = new Tween(0, {
		duration: 450,
		easing: cubicOut
	});

	$effect(() => {
		const target = Number.isFinite(value) ? value : 0;

		if (!playedKeys.has(storageKey)) {
			if (target !== 0) {
				playedKeys.add(storageKey);
				tween.set(target);
			} else {
				tween.set(0, { duration: 0 });
			}
			return;
		}

		tween.set(target, { duration: 0 });
	});
</script>

{money(tween.current)}{suffix}
