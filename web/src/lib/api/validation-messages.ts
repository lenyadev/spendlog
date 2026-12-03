export type ValidationItem = {
	loc: (string | number)[];
	msg: string;
	type: string;
	ctx?: Record<string, unknown>;
};

export function translateValidation(item: ValidationItem): string {
	const ctx = item.ctx ?? {};

	switch (item.type) {
		case 'missing':
			return 'Обязательное поле';
		case 'string_too_short':
			return `Минимум ${String(ctx.min_length)} символов`;
		case 'string_too_long':
			return `Максимум ${String(ctx.max_length)} символов`;
		case 'value_error':
			return item.msg.includes('email address') ? 'Некорректный email' : 'Некорректное значение';
		case 'int_parsing':
		case 'decimal_parsing':
		case 'decimal_type':
			return 'Должно быть числом';
		case 'greater_than':
			return `Должно быть больше ${String(ctx.gt)}`;
		case 'greater_than_equal':
			return `Должно быть не меньше ${String(ctx.ge)}`;
		case 'less_than_equal':
			return `Должно быть не больше ${String(ctx.le)}`;
		default:
			return 'Некорректное значение';
	}
}
