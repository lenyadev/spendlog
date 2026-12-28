const rub = new Intl.NumberFormat('ru-RU', { style: 'currency', currency: 'RUB' });
const day = new Intl.DateTimeFormat('ru-RU', {
	day: 'numeric',
	month: 'long',
	year: 'numeric',
	weekday: 'short'
});

export const money = (value: number) => rub.format(value);
export const dayLabel = (date: Date) => day.format(date);
export const timeLabel = (date: Date) =>
	date.toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' });
