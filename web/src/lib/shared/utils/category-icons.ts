import type { Component } from 'svelte';
import type { Schemas } from '#lib/api/client.js';
import {
	Utensils,
	Car,
	House,
	HeartPulse,
	ShoppingBag,
	Clapperboard,
	Smartphone,
	GraduationCap,
	Shirt,
	Gift,
	Dumbbell,
	Plane,
	PawPrint,
	Briefcase,
	PiggyBank,
	Ellipsis
} from '@lucide/svelte';

export type IconKey = Schemas['CategoryIcon'];
export type GroupKey = Schemas['CategoryGroup'];

export const categoryIcons: Record<IconKey, Component> = {
	food: Utensils,
	transport: Car,
	housing: House,
	health: HeartPulse,
	shopping: ShoppingBag,
	entertainment: Clapperboard,
	telecom: Smartphone,
	education: GraduationCap,
	clothes: Shirt,
	gifts: Gift,
	sport: Dumbbell,
	travel: Plane,
	pets: PawPrint,
	salary: Briefcase,
	savings: PiggyBank,
	other: Ellipsis
};

export const getCategoryIcon = (icon?: IconKey | null): Component =>
	(icon && categoryIcons[icon]) || Ellipsis;

export const categoryGroups: { value: GroupKey; title: string; subtitle: string }[] = [
	{ value: 'needs', title: 'Нужды', subtitle: 'Обязательные расходы' },
	{ value: 'wants', title: 'Желания', subtitle: 'Желаемые траты' },
	{ value: 'future', title: 'Накопления', subtitle: 'Накопления и цели' }
];

export const groupLabels: Record<GroupKey, { title: string; subtitle: string }> = {
	needs: { title: 'Нужды', subtitle: 'Обязательные расходы' },
	wants: { title: 'Желания', subtitle: 'Желаемые траты' },
	future: { title: 'Накопления', subtitle: 'Накопления и цели' }
};
