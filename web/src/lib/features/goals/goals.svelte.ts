import { onMount } from 'svelte';
import { api, type Schemas } from '#lib/api/client.js';
import { toast } from '#lib/shared/state/toast.svelte.js';

export class GoalsState {
	items = $state<Schemas['GoalRead'][]>([]);
	loading = $state(true);
	error = $state('');

	totalSaved = $derived(this.items.reduce((acc, g) => acc + Number(g.current_amount), 0));

	totalTarget = $derived(this.items.reduce((acc, g) => acc + Number(g.target_amount), 0));

	averageProgress = $derived.by(() => {
		if (!this.items.length) return 0;
		const sum = this.items.reduce((acc, g) => acc + Number(g.progress_percent), 0);
		return Math.round(sum / this.items.length);
	});

	constructor() {
		onMount(() => void this.load());
	}

	#fail(e: unknown) {
		this.error = e instanceof Error ? e.message : 'Ошибка загрузки целей';
	}

	load = async () => {
		this.loading = true;
		this.error = '';
		try {
			this.items = await api<Schemas['GoalRead'][]>('/goals');
		} catch (e) {
			this.#fail(e);
		} finally {
			this.loading = false;
		}
	};

	createGoal = async (payload: {
		name: string;
		target_amount: string;
		deadline: string | null;
	}) => {
		await api('/goals', {
			method: 'POST',
			body: JSON.stringify(payload)
		});
		toast.success('Цель создана');
		await this.load();
	};

	updateGoal = async (
		id: number,
		payload: { name: string; target_amount: string; deadline: string | null }
	) => {
		await api(`/goals/${id}`, {
			method: 'PUT',
			body: JSON.stringify(payload)
		});
		toast.success('Цель обновлена');
		await this.load();
	};

	deleteGoal = async (id: number) => {
		try {
			await api(`/goals/${id}`, { method: 'DELETE' });
			toast.success('Цель удалена');
			await this.load();
		} catch (e) {
			const msg = e instanceof Error ? e.message : 'Не удалось удалить цель';
			toast.error(msg);
			this.#fail(e);
		}
	};

	addContribution = async (
		goalId: number,
		payload: { amount: string; date: string; comment: string | null }
	) => {
		await api(`/goals/${goalId}/contributions`, {
			method: 'POST',
			body: JSON.stringify(payload)
		});
		toast.success('Цель пополнена');
		await this.load();
	};

	listContributions = async (goalId: number): Promise<Schemas['ContributionRead'][]> => {
		return await api<Schemas['ContributionRead'][]>(`/goals/${goalId}/contributions`);
	};

	deleteContribution = async (goalId: number, contributionId: number) => {
		try {
			await api(`/goals/${goalId}/contributions/${contributionId}`, { method: 'DELETE' });
			toast.success('Взнос удалён');
			await this.load();
		} catch (e) {
			toast.error(e instanceof Error ? e.message : 'Не удалось удалить взнос');
		}
	};
}
