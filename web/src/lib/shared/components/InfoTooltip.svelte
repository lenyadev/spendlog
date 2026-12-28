<script lang="ts">
	import { Tooltip } from 'bits-ui';
	import { Info } from '@lucide/svelte';

	interface Props {
		title?: string;
		text: string;
		side?: 'top' | 'bottom' | 'left' | 'right';
		class?: string;
	}

	let { title, text, side = 'top', class: className = '' }: Props = $props();
</script>

<Tooltip.Provider delayDuration={150}>
	<Tooltip.Root>
		<Tooltip.Trigger
			type="button"
			aria-label="Подсказка"
			class={[
				'inline-flex size-5 items-center justify-center rounded-full text-muted-foreground transition-colors hover:bg-muted hover:text-foreground focus:outline-none',
				className
			]}
		>
			<Info class="size-4" />
		</Tooltip.Trigger>

		<Tooltip.Portal>
			<Tooltip.Content
				{side}
				sideOffset={8}
				collisionPadding={16}
				class="z-50 max-w-xs animate-in rounded-xl border border-border bg-popover px-4 py-3 shadow-xl fade-in-0 zoom-in-95 data-[state=closed]:animate-out data-[state=closed]:fade-out-0 data-[state=closed]:zoom-out-95"
			>
				{#if title}
					<p class="text-sm font-semibold text-foreground">{title}</p>
				{/if}
				<p class={['text-sm leading-relaxed text-muted-foreground', title && 'mt-1']}>
					{text}
				</p>
			</Tooltip.Content>
		</Tooltip.Portal>
	</Tooltip.Root>
</Tooltip.Provider>
