import type { CategoryGroup } from '#lib/api/categories.js';

export interface StarterCategory {
	name: string;
	group: CategoryGroup;
}

export const defaultCategories: readonly StarterCategory[] = [
	// needs
	{ name: 'Жильё', group: 'needs' },
	{ name: 'Еда', group: 'needs' },
	{ name: 'Транспорт', group: 'needs' },
	{ name: 'Связь', group: 'needs' },
	{ name: 'Здоровье', group: 'needs' },
	// wants
	{ name: 'Покупки', group: 'wants' },
	{ name: 'Развлечения', group: 'wants' },
	{ name: 'Прочее', group: 'wants' },
	// future
	{ name: 'Накопления', group: 'future' }
];
