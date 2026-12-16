import type { CategoryGroup, CategoryIcon } from '#lib/api/categories.js';

export interface StarterCategory {
	name: string;
	group: CategoryGroup;
	icon: CategoryIcon | null;
}

export const defaultCategories: readonly StarterCategory[] = [
	// needs
	{ name: 'Жильё', group: 'needs', icon: 'housing' },
	{ name: 'Еда', group: 'needs', icon: 'food' },
	{ name: 'Транспорт', group: 'needs', icon: 'transport' },
	{ name: 'Связь', group: 'needs', icon: 'telecom' },
	{ name: 'Здоровье', group: 'needs', icon: 'health' },
	// wants
	{ name: 'Покупки', group: 'wants', icon: 'shopping' },
	{ name: 'Развлечения', group: 'wants', icon: 'entertainment' },
	{ name: 'Прочее', group: 'wants', icon: 'other' },
	// future
	{ name: 'Накопления', group: 'future', icon: 'savings' }
];
