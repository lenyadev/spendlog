export const CURRENCY_SYMBOL = '₽';
export const NBSP = '\u00A0';

/** "1234567.5" -> "1 234 567,50" (без Number, только работа со строкой) */
export function formatMoney(amount: string): string {
	const negative = amount.startsWith('-');
	const [intPart, fracPart = ''] = amount.replace('-', '').split('.');
	const grouped = intPart.replace(/\B(?=(\d{3})+(?!\d))/g, NBSP);
	const fraction = fracPart.padEnd(2, '0').slice(0, 2);
	return `${negative ? '−' : ''}${grouped},${fraction}${NBSP}${CURRENCY_SYMBOL}`;
}

/** Ввод пользователя -> строка для API, либо null, если формат неверный */
export function normalizeAmount(input: string): string | null {
	const value = input.replace(/\s/g, '').replace(',', '.');
	return /^\d{1,10}(\.\d{1,2})?$/.test(value) ? value : null;
}

/** "1234.50" -> 123450n (копейки как BigInt, без Number) */
export function toCents(amount: string): bigint {
	const negative = amount.startsWith('-');
	const [intPart, fracPart = ''] = amount.replace('-', '').split('.');
	const cents = BigInt(intPart + fracPart.padEnd(2, '0').slice(0, 2));
	return negative ? -cents : cents;
}

/** Доля part от total в процентах с одним знаком: "35.8" */
export function formatShare(part: string, total: string): string {
	const totalCents = toCents(total);
	if (totalCents <= 0n) return '0.0';
	const permille = (toCents(part) * 1000n) / totalCents;
	return `${permille / 10n}.${permille % 10n}`;
}

/** 123450n -> "1234.50" (обратная операция к toCents, без Number) */
export function fromCents(cents: bigint): string {
	const negative = cents < 0n;
	const abs = negative ? -cents : cents;
	const whole = abs / 100n;
	const fraction = (abs % 100n).toString().padStart(2, '0');
	return `${negative ? '-' : ''}${whole}.${fraction}`;
}

/** Форматирует числовую строку при вводе: "15000.5" -> "15 000,5" */
export function formatAmountInput(raw: string): string {
	const cleaned = raw.replace(/[\s\u00A0]/g, '').replace('.', ',');
	if (!cleaned) return '';
	if (!/^\d*(,\d*)?$/.test(cleaned)) return raw;

	const commaIndex = cleaned.indexOf(',');
	const intPart = commaIndex >= 0 ? cleaned.slice(0, commaIndex) : cleaned;
	const fracPart = commaIndex >= 0 ? cleaned.slice(commaIndex + 1) : '';
	const grouped = intPart.replace(/\B(?=(\d{3})+(?!\d))/g, NBSP);

	return commaIndex >= 0 ? `${grouped},${fracPart}` : grouped;
}
