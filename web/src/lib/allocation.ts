import type { AllocationGroupItem } from '#lib/api/reports.js';

export interface GroupAllocationView {
	group: AllocationGroupItem['group'];
	amount: string;
	targetShare: number;
	factShare: number | null;
	factLabel: string;
	targetLabel: string;
	diffTenths: number | null;
	deviationLabel: string | null;
}

function toTenths(value: string): number {
	return Math.round(Number(value) * 10);
}

function formatTenths(tenths: number): string {
	return (tenths / 10).toFixed(1).replace('.', ',');
}

export function formatDeviationLabel(diffTenths: number | null): string | null {
	if (diffTenths === null || diffTenths <= 0) return null;

	const absLabel = formatTenths(diffTenths);
	return `Выше ориентира на ${absLabel}%`;
}

export function buildGroupAllocationView(item: AllocationGroupItem): GroupAllocationView {
	const targetTenths = toTenths(item.target_share);
	const factTenths = item.share !== null ? toTenths(item.share) : null;
	const diffTenths = factTenths !== null ? factTenths - targetTenths : null;

	return {
		group: item.group,
		amount: item.amount,
		targetShare: Number(item.target_share),
		factShare: item.share !== null ? Number(item.share) : null,
		factLabel: factTenths !== null ? `${formatTenths(factTenths)}%` : '—',
		targetLabel: `${formatTenths(targetTenths)}%`,
		diffTenths,
		deviationLabel: formatDeviationLabel(diffTenths)
	};
}
