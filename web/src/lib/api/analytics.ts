import { request } from './client';
import type { components } from './schema';

export type AnalyticsComparison = components['schemas']['AnalyticsComparisonResponse'];
export type CategoryComparisonItem = components['schemas']['CategoryComparisonItem'];
export type GroupComparisonItem = components['schemas']['GroupComparisonItem'];
export type TopExpenseItem = components['schemas']['TopExpenseItem'];
export type InsightItem = components['schemas']['InsightItem'];

export function getAnalyticsComparison() {
	return request<AnalyticsComparison>('GET', '/analytics/comparison');
}
