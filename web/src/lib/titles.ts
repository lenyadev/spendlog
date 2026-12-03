const titles: Record<string, string> = {
	'/': 'Главная',
	'/dashboard': 'Обзор',
	'/transactions': 'Операции',
	'/categories': 'Категории',
	'/limit': 'Лимит',
	'/reports': 'Отчёты',
	'/login': 'Вход',
	'/register': 'Регистрация'
};

/** "/limit/" -> "Лимит · Spendlog"; неизвестный путь -> страница не найдена */
export function pageTitle(pathname: string): string {
	const normalized = pathname.replace(/\/+$/, '') || '/';
	const title = titles[normalized] ?? 'Страница не найдена';
	return `${title} · Spendlog`;
}
