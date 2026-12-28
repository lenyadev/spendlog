import type { Schemas } from '#lib/api/client.ts';

type Item = Schemas['TransactionRead'];

export const signed = (t: Item) => (t.type === 'income' ? 1 : -1) * Number(t.amount);
export const sum = (list: Item[]) =>
	list.reduce((acc, t) => acc + Math.round(signed(t) * 100), 0) / 100;
