import type { CategoryGroup } from '#lib/api/categories.js';

export interface CategoryGroupMeta {
	value: CategoryGroup;
	label: string;
	dotClass: string;
}

export interface CategoryGroupOption {
	value: CategoryGroup | '';
	label: string;
	dotClass?: string;
}

export const CATEGORY_GROUPS: readonly CategoryGroupMeta[] = [
	{
		value: 'needs',
		label: 'Нужды',
		dotClass: 'bg-muted-foreground'
	},
	{
		value: 'wants',
		label: 'Желания',
		dotClass: 'bg-warning'
	},
	{
		value: 'future',
		label: 'Будущее',
		dotClass: 'bg-primary'
	}
];

export const CATEGORY_GROUP_MAP: Record<CategoryGroup, CategoryGroupMeta> = {
	needs: CATEGORY_GROUPS[0],
	wants: CATEGORY_GROUPS[1],
	future: CATEGORY_GROUPS[2]
};

export const CATEGORY_GROUP_OPTIONS: readonly CategoryGroupOption[] = [
	{ value: '', label: 'Без группы' },
	...CATEGORY_GROUPS.map(({ value, label, dotClass }) => ({
		value,
		label,
		dotClass
	}))
];
