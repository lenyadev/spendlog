const pad = (n: number) => String(n).padStart(2, '0');

/** "2026-11-29T14:30" (datetime-local, местное время) -> ISO с поясом для API */
export function toApiDate(local: string): string {
	return new Date(local).toISOString();
}

/** ISO из API -> значение для <input type="datetime-local"> в местном времени */
export function fromApiDate(iso: string): string {
	const d = new Date(iso);
	return (
		`${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}` +
		`T${pad(d.getHours())}:${pad(d.getMinutes())}`
	);
}

/** Текущий момент для значения по умолчанию в форме */
export function nowLocalInput(): string {
	return fromApiDate(new Date().toISOString());
}

/** ISO из API -> "29 нояб. 2026 г., 14:30" в местном времени */
export function formatDate(iso: string): string {
	return new Date(iso).toLocaleString('ru-RU', {
		dateStyle: 'medium',
		timeStyle: 'short'
	});
}

function toDateInput(d: Date): string {
	return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}

/** Сегодня в местном времени: "2026-11-29" (для <input type="date">) */
export function todayDate(): string {
	return toDateInput(new Date());
}

/** Первое число текущего месяца: "2026-11-01" */
export function monthStartDate(): string {
	const now = new Date();
	return toDateInput(new Date(now.getFullYear(), now.getMonth(), 1));
}

/** "2026-11-01" -> "Ноябрь 2026" */
export function formatMonth(iso: string): string {
	const text = new Date(`${iso.slice(0, 10)}T00:00`)
		.toLocaleDateString('ru-RU', { month: 'long', year: 'numeric' })
		.replace(/\s*г\.$/, '');
	return text.charAt(0).toUpperCase() + text.slice(1);
}

/** Начало периода для API: бэкенд принимает только дату "YYYY-MM-DD" */
export function dayStartToApi(date: string): string {
	return toApiDate(`${date}T00:00`);
}

/** Конец периода для API: тоже дата, бэкенд включает этот день целиком */
export function dayEndToApi(date: string): string {
	return toApiDate(`${date}T23:59:59`);
}

export type PeriodPreset = 'today' | 'week' | 'month' | 'prev-month';

/** Период для быстрых кнопок: даты "YYYY-MM-DD" в местном времени */
export function presetRange(
	preset: PeriodPreset,
	now: Date = new Date()
): { from: string; to: string } {
	const y = now.getFullYear();
	const m = now.getMonth();
	const d = now.getDate();

	switch (preset) {
		case 'today':
			return { from: toDateInput(now), to: toDateInput(now) };
		case 'week':
			return { from: toDateInput(new Date(y, m, d - 6)), to: toDateInput(now) };
		case 'month':
			return { from: toDateInput(new Date(y, m, 1)), to: toDateInput(now) };
		case 'prev-month':
			return {
				from: toDateInput(new Date(y, m - 1, 1)),
				to: toDateInput(new Date(y, m, 0))
			};
	}
}

/** Последний день месяца: "2026-11-30" (учитывает 28/29/30/31 и високосные годы) */
export function monthEndDate(now: Date = new Date()): string {
	return toDateInput(new Date(now.getFullYear(), now.getMonth() + 1, 0));
}

/** Начало персонализированного периода: "YYYY-MM-DD" (день 1..28) */
export function periodStartDate(periodStartDay: number, now: Date = new Date()): string {
	const y = now.getFullYear();
	const m = now.getMonth();
	if (now.getDate() < periodStartDay) {
		const prevMonth = m === 0 ? 11 : m - 1;
		const prevYear = m === 0 ? y - 1 : y;
		return toDateInput(new Date(prevYear, prevMonth, periodStartDay));
	}
	return toDateInput(new Date(y, m, periodStartDay));
}
