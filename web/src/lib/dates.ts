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
    timeStyle: 'short',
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

/** Начало суток для API. Формат даты в запросах меняется только здесь */
export function dayStartToApi(date: string): string {
  return toApiDate(`${date}T00:00`);
}

/** Конец суток для API */
export function dayEndToApi(date: string): string {
  return toApiDate(`${date}T23:59:59`);
}

/** "2026-11-01" -> "Ноябрь 2026" */
export function formatMonth(iso: string): string {
  const text = new Date(`${iso.slice(0, 10)}T00:00`)
    .toLocaleDateString('ru-RU', { month: 'long', year: 'numeric' })
    .replace(/\s*г\.$/, '');
  return text.charAt(0).toUpperCase() + text.slice(1);
}
