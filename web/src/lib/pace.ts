import { CURRENCY_SYMBOL, NBSP, fromCents, toCents } from './money.js';

export type PaceKind = 'on-track' | 'ahead' | 'far-ahead';

export interface PaceInfo {
	kind: PaceKind;
	label: string;
}

const MS_PER_DAY = 86_400_000;

function parseIsoDayUtc(isoDate: string): number {
	const [y, m, d] = isoDate.slice(0, 10).split('-').map(Number);
	return Date.UTC(y, m - 1, d);
}

/**
 * Считает, сколько можно тратить в день до конца месяца (включая сегодня).
 * Делит остаток в копейках целочисленно на оставшиеся дни (округление вниз).
 */
export function dailyAllowance(
	remaining: string | null,
	today: string,
	monthEnd: string
): string | null {
	if (remaining === null) return null;

	const remainingCents = toCents(remaining);
	if (remainingCents <= 0n) return '0.00';

	const todayMs = parseIsoDayUtc(today);
	const endMs = parseIsoDayUtc(monthEnd);
	const diffDays = Math.floor((endMs - todayMs) / MS_PER_DAY) + 1;
	const daysLeft = Math.max(1, diffDays);

	return fromCents(remainingCents / BigInt(daysLeft));
}

/**
 * Определяет статус темпа трат по доле потраченного лимита (0..1) и прошедшей доле месяца (0..1).
 */
export function paceStatus(spentShare: number, monthShare: number): PaceInfo {
	const delta = spentShare - monthShare;

	if (delta > 0.15) {
		return { kind: 'far-ahead', label: 'Сильный перерасход темпа' };
	}
	if (delta > 0.05) {
		return { kind: 'ahead', label: 'Траты быстрее графика' };
	}
	return { kind: 'on-track', label: 'Траты по графику' };
}

/** Вычисляет долю прошедшего месяца от 0 до 1 (включая сегодняшний день) */
export function calcMonthShare(monthStart: string, today: string, monthEnd: string): number {
	const startMs = parseIsoDayUtc(monthStart);
	const endMs = parseIsoDayUtc(monthEnd);
	const todayMs = Math.min(Math.max(parseIsoDayUtc(today), startMs), endMs);

	const totalDays = Math.floor((endMs - startMs) / MS_PER_DAY) + 1;
	const passedDays = Math.floor((todayMs - startMs) / MS_PER_DAY) + 1;

	return totalDays > 0 ? passedDays / totalDays : 1;
}

/** "1450.75" -> "1 450 ₽" (для фразы «Можно тратить около ... в день») */
export function formatWholeRubles(amount: string): string {
	const intPart = amount.replace('-', '').split('.')[0] || '0';
	const grouped = intPart.replace(/\B(?=(\d{3})+(?!\d))/g, NBSP);
	return `${grouped}${NBSP}${CURRENCY_SYMBOL}`;
}
