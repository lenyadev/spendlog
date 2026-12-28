/** Формат YYYY-MM-DD в локальной таймзоне (для query-параметров отчётов) */
export function toDateOnly(d: Date): string {
	const y = d.getFullYear();
	const m = String(d.getMonth() + 1).padStart(2, '0');
	const day = String(d.getDate()).padStart(2, '0');
	return `${y}-${m}-${day}`;
}

/** Формат YYYY-MM (для /reports/allocation и бюджета) */
export function toMonthKey(d: Date): string {
	return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`;
}

/** Определяет активный финансовый месяц с учётом дня начала периода */
export function getInitialPeriodMonth(startDay: number, now = new Date()): Date {
	const base = new Date(now.getFullYear(), now.getMonth(), 1);
	if (now.getDate() < startDay) {
		base.setMonth(base.getMonth() - 1);
	}
	return base;
}

/** Границы финансового периода [start, end] для выбранного месяца и дня старта */
export function getPeriodBounds(month: Date, startDay = 1): { start: Date; end: Date } {
	const start = new Date(month.getFullYear(), month.getMonth(), startDay);
	const end = new Date(new Date(month.getFullYear(), month.getMonth() + 1, startDay).getTime() - 1);
	return { start, end };
}
