import type { CategoryReport } from '#lib/api/reports.js';
import type { CategoryGroup } from '#lib/api/categories.js';
import { fromCents, toCents } from '#lib/money.js';

export type GroupStat = { amount: string; percent: number };

export type GroupTotalsSummary = {
	hasExpenses: boolean;
	needs: GroupStat;
	wants: GroupStat;
	future: GroupStat;
	ungrouped: GroupStat;
};

export function calculateGroupTotals(items: CategoryReport['items']): GroupTotalsSummary {
	const cents: Record<CategoryGroup | 'ungrouped', bigint> = {
		needs: 0n,
		wants: 0n,
		future: 0n,
		ungrouped: 0n
	};

	for (const item of items) {
		const key = item.group ?? 'ungrouped';
		cents[key] += toCents(item.total);
	}

	const totalCents = cents.needs + cents.wants + cents.future + cents.ungrouped;
	const pct = (part: bigint) =>
		totalCents > 0n ? Math.round(Number((part * 1000n) / totalCents) / 10) : 0;

	return {
		hasExpenses: totalCents > 0n,
		needs: { amount: fromCents(cents.needs), percent: pct(cents.needs) },
		wants: { amount: fromCents(cents.wants), percent: pct(cents.wants) },
		future: { amount: fromCents(cents.future), percent: pct(cents.future) },
		ungrouped: { amount: fromCents(cents.ungrouped), percent: pct(cents.ungrouped) }
	};
}
