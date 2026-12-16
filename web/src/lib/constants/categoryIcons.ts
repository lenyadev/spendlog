import {
	Car,
	Dumbbell,
	Gamepad2,
	Gift,
	GraduationCap,
	HeartPulse,
	House,
	PawPrint,
	PiggyBank,
	Plane,
	Shapes,
	Shirt,
	ShoppingBag,
	Smartphone,
	Tag,
	Utensils,
	Wallet
} from '@lucide/svelte';
import type { CategoryIcon } from '#lib/api/categories.js';

export type CategoryIconComponent = typeof Tag;

export type CategoryIconMeta = {
	icon: CategoryIconComponent;
	label: string;
};

export const FALLBACK_CATEGORY_ICON: CategoryIconMeta = {
	icon: Tag,
	label: 'Без иконки'
};

export const CATEGORY_ICONS: Record<CategoryIcon, CategoryIconMeta> = {
	food: { icon: Utensils, label: 'Еда' },
	transport: { icon: Car, label: 'Транспорт' },
	housing: { icon: House, label: 'Жильё' },
	health: { icon: HeartPulse, label: 'Здоровье' },
	shopping: { icon: ShoppingBag, label: 'Покупки' },
	entertainment: { icon: Gamepad2, label: 'Развлечения' },
	telecom: { icon: Smartphone, label: 'Связь' },
	education: { icon: GraduationCap, label: 'Образование' },
	clothes: { icon: Shirt, label: 'Одежда' },
	gifts: { icon: Gift, label: 'Подарки' },
	sport: { icon: Dumbbell, label: 'Спорт' },
	travel: { icon: Plane, label: 'Путешествия' },
	pets: { icon: PawPrint, label: 'Питомцы' },
	salary: { icon: Wallet, label: 'Зарплата' },
	savings: { icon: PiggyBank, label: 'Накопления' },
	other: { icon: Shapes, label: 'Прочее' }
};

export const CATEGORY_ICON_LIST = (
	Object.entries(CATEGORY_ICONS) as [CategoryIcon, CategoryIconMeta][]
).map(([key, meta]) => ({
	key,
	...meta
}));

export function getCategoryIconMeta(icon: CategoryIcon | null | undefined): CategoryIconMeta {
	if (!icon) return FALLBACK_CATEGORY_ICON;
	return CATEGORY_ICONS[icon] ?? FALLBACK_CATEGORY_ICON;
}
