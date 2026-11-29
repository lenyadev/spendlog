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
