<script lang="ts">
	import { tick } from 'svelte';
	import { cn, type WithElementRef } from '#lib/utils.js';
	import { formatAmountInput } from '#lib/money.js';
	import type { HTMLInputAttributes, HTMLInputTypeAttribute } from 'svelte/elements';

	type InputType = Exclude<HTMLInputTypeAttribute, 'file'>;

	type Props = WithElementRef<
		Omit<HTMLInputAttributes, 'type'> &
			({ type: 'file'; files?: FileList | null } | { type?: InputType; files?: undefined })
	>;

	let {
		ref = $bindable(null),
		value = $bindable(),
		type,
		files = $bindable(),
		class: className,
		'data-slot': dataSlot = 'input',
		oninput,
		...restProps
	}: Props = $props();

	const isDecimal = $derived(restProps.inputmode === 'decimal');

	// Форматируем начальное/программно переданное значение (например, при редактировании)
	$effect(() => {
		if (!isDecimal || typeof value !== 'string' || !value) return;
		const formatted = formatAmountInput(value);
		if (formatted !== value) {
			value = formatted;
		}
	});

	async function handleInput(event: Event & { currentTarget: HTMLInputElement }) {
		if (isDecimal) {
			const input = event.currentTarget;
			const raw = input.value;
			const cursor = input.selectionStart ?? raw.length;
			const meaningfulBefore = raw.slice(0, cursor).replace(/[\s\u00A0]/g, '').length;

			const formatted = formatAmountInput(raw);
			if (formatted !== raw) {
				value = formatted;
				input.value = formatted;

				await tick();
				let count = 0;
				let nextPos = formatted.length;
				for (let i = 0; i < formatted.length; i++) {
					if (!/[\s\u00A0]/.test(formatted[i])) {
						count++;
					}
					if (count >= meaningfulBefore) {
						nextPos = i + 1;
						break;
					}
				}
				if (meaningfulBefore === 0) nextPos = 0;
				input.setSelectionRange(nextPos, nextPos);
			}
		}

		oninput?.(event);
	}
</script>

{#if type === 'file'}
	<input
		bind:this={ref}
		data-slot={dataSlot}
		class={cn(
			'dark:bg-input/30 border-input focus-visible:border-ring focus-visible:ring-ring/50 aria-invalid:ring-destructive/20 dark:aria-invalid:ring-destructive/40 aria-invalid:border-destructive dark:aria-invalid:border-destructive/50 file:text-foreground placeholder:text-muted-foreground h-9 w-full min-w-0 rounded-lg border bg-transparent px-2.5 py-1 text-base shadow-xs transition-[color,box-shadow] outline-none file:inline-flex file:h-7 file:border-0 file:bg-transparent file:text-sm file:font-medium focus-visible:ring-3 disabled:pointer-events-none disabled:cursor-not-allowed disabled:opacity-50 aria-invalid:ring-3 md:text-sm',
			className
		)}
		type="file"
		bind:files
		bind:value
		{...restProps}
	/>
{:else}
	<input
		bind:this={ref}
		data-slot={dataSlot}
		class={cn(
			'dark:bg-input/30 border-input focus-visible:border-ring focus-visible:ring-ring/50 aria-invalid:ring-destructive/20 dark:aria-invalid:ring-destructive/40 aria-invalid:border-destructive dark:aria-invalid:border-destructive/50 file:text-foreground placeholder:text-muted-foreground h-9 w-full min-w-0 rounded-lg border bg-transparent px-2.5 py-1 text-base shadow-xs transition-[color,box-shadow] outline-none file:inline-flex file:h-7 file:border-0 file:bg-transparent file:text-sm file:font-medium focus-visible:ring-3 disabled:pointer-events-none disabled:cursor-not-allowed disabled:opacity-50 aria-invalid:ring-3 md:text-sm',
			className
		)}
		{type}
		bind:value
		oninput={handleInput}
		{...restProps}
	/>
{/if}
