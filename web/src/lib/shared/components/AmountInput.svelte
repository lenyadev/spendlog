<script lang="ts">
	import { Input } from '#lib/shared/ui/input/index.js';

	interface Props {
		id?: string;
		value: string;
		placeholder?: string;
		required?: boolean;
		class?: string;
	}

	let {
		id = 'amount',
		value = $bindable(''),
		placeholder = '0,00',
		required = false,
		class: className = ''
	}: Props = $props();

	let inputEl: HTMLInputElement | null = $state(null);

	function formatDisplay(raw: string): string {
		if (!raw) return '';
		const [intPart = '', decPart] = raw.split('.');
		const formattedInt = intPart.replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
		return decPart !== undefined ? `${formattedInt},${decPart}` : formattedInt;
	}

	function sanitizeRaw(text: string): string {
		// Оставляем только цифры, точку и запятую; запятую меняем на точку
		let cleaned = text
			.replace(/\s+/g, '')
			.replace(/,/g, '.')
			.replace(/[^\d.]/g, '');

		// Оставляем только первую точку
		const firstDot = cleaned.indexOf('.');
		if (firstDot !== -1) {
			const before = cleaned.slice(0, firstDot);
			const after = cleaned
				.slice(firstDot + 1)
				.replace(/\./g, '')
				.slice(0, 2);
			cleaned = `${before}.${after}`;
		}

		// Убираем лишние ведущие нули (кроме "0" или "0.xx")
		if (cleaned.length > 1 && cleaned.startsWith('0') && cleaned[1] !== '.') {
			cleaned = cleaned.replace(/^0+/, '') || '0';
		}

		// Ограничиваем целую часть 10 знаками
		const [intPart = '', decPart] = cleaned.split('.');
		const trimmedInt = intPart.slice(0, 10);
		return decPart !== undefined ? `${trimmedInt}.${decPart}` : trimmedInt;
	}

	const displayValue = $derived(formatDisplay(value));

	function handleInput(e: Event) {
		const el = e.currentTarget as HTMLInputElement;
		const cursor = el.selectionStart ?? el.value.length;

		// Считаем сколько значимых символов (цифр или разделителя) было до курсора
		const meaningfulBefore = el.value.slice(0, cursor).replace(/[^\d.,]/g, '').length;

		const nextRaw = sanitizeRaw(el.value);
		const nextFormatted = formatDisplay(nextRaw);

		value = nextRaw;
		el.value = nextFormatted;

		// Восстанавливаем позицию курсора с учётом добавленных/удалённых пробелов
		let seen = 0;
		let nextCursor = nextFormatted.length;
		for (let i = 0; i < nextFormatted.length; i++) {
			if (seen >= meaningfulBefore) {
				nextCursor = i;
				break;
			}
			if (/[\d,]/.test(nextFormatted[i])) seen++;
		}
		el.setSelectionRange(nextCursor, nextCursor);
	}
</script>

<div class="relative">
	<Input
		bind:ref={inputEl}
		{id}
		type="text"
		inputmode="decimal"
		{placeholder}
		{required}
		value={displayValue}
		oninput={handleInput}
		class={['h-11 rounded-xl bg-background pr-9 text-lg font-bold tabular-nums', className]}
	/>
	<span
		class="pointer-events-none absolute top-1/2 right-3.5 -translate-y-1/2 text-base font-semibold text-muted-foreground"
	>
		₽
	</span>
</div>
