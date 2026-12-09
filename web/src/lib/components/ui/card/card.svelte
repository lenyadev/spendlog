<script lang="ts">
	import { cn, type WithElementRef } from '#lib/utils.js';
	import type { HTMLAttributes } from 'svelte/elements';

	let {
		ref = $bindable(null),
		class: className,
		children,
		size = 'default',
		...restProps
	}: WithElementRef<HTMLAttributes<HTMLDivElement>> & { size?: 'default' | 'sm' } = $props();
</script>

<div
	bind:this={ref}
	data-slot="card"
	data-size={size}
	class={cn(
		'bg-card/65 text-card-foreground ring-foreground/10 group/card flex flex-col gap-(--card-spacing) overflow-hidden rounded-2xl py-(--card-spacing) text-sm shadow-[0_8px_30px_rgb(0,0,0,0.04),inset_0_1px_0_0_rgba(255,255,255,0.65)] ring-1 backdrop-blur-xl [--card-spacing:--spacing(6)] has-[>img:first-child]:pt-0 data-[size=sm]:[--card-spacing:--spacing(4)] dark:shadow-[0_8px_30px_rgb(0,0,0,0.28),inset_0_1px_0_0_rgba(255,255,255,0.09)] dark:ring-white/10 *:[img:first-child]:rounded-t-2xl *:[img:last-child]:rounded-b-2xl',
		className
	)}
	{...restProps}
>
	{@render children?.()}
</div>
