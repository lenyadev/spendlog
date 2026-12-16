<script lang="ts">
	import { ChevronDown, X } from '@lucide/svelte';
	import type { CategoryIcon } from '#lib/api/categories.js';
	import { CATEGORY_ICON_LIST, getCategoryIconMeta } from '#lib/constants/categoryIcons.js';

	type Props = {
		value?: CategoryIcon | null;
		disabled?: boolean;
		align?: 'left' | 'right';
	};

	let {
		value = $bindable<CategoryIcon | null>(null),
		disabled = false,
		align = 'left'
	}: Props = $props();

	let open = $state(false);
	let triggerEl = $state<HTMLButtonElement | null>(null);
	let popoverEl = $state<HTMLDivElement | null>(null);
	let coords = $state<{ top: number; left: number }>({ top: 0, left: 0 });

	const POPOVER_WIDTH = 204;

	const selectedMeta = $derived(getCategoryIconMeta(value));
	const SelectedIcon = $derived(selectedMeta.icon);

	function portal(node: HTMLElement) {
		document.body.appendChild(node);
		return {
			destroy() {
				node.remove();
			}
		};
	}

	function updatePosition() {
		if (!triggerEl) return;
		const rect = triggerEl.getBoundingClientRect();
		const popoverHeight = popoverEl?.offsetHeight || 236;
		const spaceBelow = window.innerHeight - rect.bottom;
		const openUpward = spaceBelow < popoverHeight && rect.top > popoverHeight;

		const top = openUpward
			? Math.max(8, rect.top - popoverHeight - 6)
			: Math.min(window.innerHeight - popoverHeight - 8, rect.bottom + 6);

		let left = align === 'right' ? rect.right - POPOVER_WIDTH : rect.left;
		left = Math.max(8, Math.min(window.innerWidth - POPOVER_WIDTH - 8, left));

		coords = { top, left };
	}

	function toggleOpen() {
		if (!open) {
			updatePosition();
		}
		open = !open;
	}

	function selectIcon(key: CategoryIcon | null) {
		value = key;
		open = false;
	}

	$effect(() => {
		if (!open) return;

		updatePosition();

		function handlePointerDown(event: PointerEvent) {
			const target = event.target as Node;
			if (triggerEl?.contains(target) || popoverEl?.contains(target)) return;
			open = false;
		}

		function handleKeyDown(event: KeyboardEvent) {
			if (event.key === 'Escape') {
				open = false;
			}
		}

		document.addEventListener('pointerdown', handlePointerDown);
		document.addEventListener('keydown', handleKeyDown);
		window.addEventListener('resize', updatePosition);
		window.addEventListener('scroll', updatePosition, true);
		return () => {
			document.removeEventListener('pointerdown', handlePointerDown);
			document.removeEventListener('keydown', handleKeyDown);
			window.removeEventListener('resize', updatePosition);
			window.removeEventListener('scroll', updatePosition, true);
		};
	});
</script>

<button
	bind:this={triggerEl}
	type="button"
	{disabled}
	onclick={toggleOpen}
	aria-haspopup="listbox"
	aria-expanded={open}
	aria-label="Выбрать иконку категории: {selectedMeta.label}"
	title="Иконка: {selectedMeta.label}"
	class="inline-flex h-9 shrink-0 items-center gap-1.5 rounded-lg border border-input bg-input/30 px-2.5 text-sm shadow-xs transition-[color,box-shadow] outline-none hover:bg-input/50 focus-visible:border-ring focus-visible:ring-[3px] focus-visible:ring-ring/50 disabled:pointer-events-none disabled:opacity-50"
>
	<SelectedIcon class="size-4 {value ? 'text-primary' : 'text-muted-foreground'}" />
	<ChevronDown class="size-3.5 text-muted-foreground opacity-60" />
</button>

{#if open}
	<div
		use:portal
		bind:this={popoverEl}
		role="listbox"
		aria-label="Список иконок"
		style="top: {coords.top}px; left: {coords.left}px; width: {POPOVER_WIDTH}px;"
		class="fixed z-50 rounded-lg border border-border bg-popover p-2 text-popover-foreground shadow-lg"
	>
		<div class="grid grid-cols-4 gap-1">
			{#each CATEGORY_ICON_LIST as item (item.key)}
				{@const ItemIcon = item.icon}
				{@const isSelected = value === item.key}
				<button
					type="button"
					role="option"
					aria-selected={isSelected}
					aria-label={item.label}
					title={item.label}
					onclick={() => selectIcon(item.key)}
					class="flex size-10 items-center justify-center rounded-lg transition-colors {isSelected
						? 'bg-primary text-primary-foreground'
						: 'text-foreground hover:bg-accent hover:text-accent-foreground'}"
				>
					<ItemIcon class="size-5" />
				</button>
			{/each}
		</div>

		{#if value !== null}
			<button
				type="button"
				onclick={() => selectIcon(null)}
				class="mt-1.5 flex w-full items-center justify-center gap-1.5 rounded-lg border-t pt-2 pb-1 text-xs text-muted-foreground transition-colors hover:bg-accent hover:text-foreground"
			>
				<X class="size-3.5" />
				<span>Без иконки</span>
			</button>
		{/if}
	</div>
{/if}
