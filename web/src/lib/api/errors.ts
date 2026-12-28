const EXACT_MESSAGES: Record<string, string> = {
	// Авторизация и пользователи
	'Email already registered': 'Этот email уже зарегистрирован',
	'Incorrect email or password': 'Неверный email или пароль',
	'Could not validate credentials': 'Сессия истекла, войдите снова',
	'Inactive user': 'Аккаунт деактивирован',
	'Not authenticated': 'Необходимо войти в аккаунт',
	'Registration is disabled': 'Регистрация новых пользователей закрыта',

	// Категории, теги, шаблоны
	'Category already exists': 'Категория с таким названием уже существует',
	'Category not found': 'Категория не найдена',
	'Tag already exists': 'Тег с таким названием уже существует',
	'Tag not found': 'Тег не найден',
	'Template not found': 'Шаблон не найден',

	// Операции и бюджеты
	'Transaction not found': 'Операция не найдена',
	'Budget limit not found': 'Лимит бюджета не найден',
	'Invalid date range': 'Дата окончания не может быть раньше даты начала',
	'Percentages must sum to 100': 'Сумма долей должна составлять 100%',

	// Цели
	'Goal not found': 'Цель не найдена',
	'Contribution not found': 'Взнос не найден'
};

const PATTERN_RULES: [RegExp, (match: RegExpMatchArray) => string][] = [
	[/value is not a valid email address/i, () => 'Введите корректный email'],
	[/field required/i, () => 'Обязательное поле не заполнено'],
	[/ensure this value is greater than 0/i, () => 'Значение должно быть больше нуля'],
	[/input should be greater than 0/i, () => 'Сумма должна быть больше нуля'],
	[/input should be a valid number/i, () => 'Введите корректное число'],
	[/input should be a valid date/i, () => 'Укажите корректную дату'],
	[/string should have at least (\d+) characters/i, (m) => `Минимальная длина — ${m[1]} символов`],
	[/string should have at most (\d+) characters/i, (m) => `Максимальная длина — ${m[1]} символов`],
	[/already exists/i, () => 'Такая запись уже существует'],
	[/not found/i, () => 'Запись не найдена']
];

export function translateApiError(raw: unknown, status?: number): string {
	if (typeof raw === 'string') {
		const trimmed = raw.trim();
		if (EXACT_MESSAGES[trimmed]) return EXACT_MESSAGES[trimmed];

		for (const [pattern, formatter] of PATTERN_RULES) {
			const match = trimmed.match(pattern);
			if (match) return formatter(match);
		}
		return trimmed;
	}

	// Обработка массива ошибок валидации Pydantic (422)
	if (Array.isArray(raw) && raw.length > 0) {
		const first = raw[0];
		if (first && typeof first === 'object' && 'msg' in first) {
			return translateApiError(String(first.msg), status);
		}
	}

	// Фоллбэк по HTTP-статусу
	if (status === 401) return 'Неверный логин или пароль';
	if (status === 403) return 'Доступ запрещён';
	if (status === 404) return 'Данные не найдены';
	if (status === 422) return 'Проверьте правильность заполнения полей';
	if (status && status >= 500) return 'Ошибка сервера, попробуйте позже';

	return 'Произошла ошибка при выполнении запроса';
}
