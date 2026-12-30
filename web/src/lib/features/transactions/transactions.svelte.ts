import { api, type Schemas } from '#lib/api/client.js';
import { useAppState } from '#lib/shared/state/app.svelte.js';
import { toast } from '#lib/shared/state/toast.svelte.ts';
import { getInitialPeriodMonth, getPeriodBounds } from '#lib/shared/utils/dates.js';
import { createPoller } from '#lib/shared/utils/polling.svelte.js';

export class TransactionsState {
	app = useAppState();
	#initializedMonth = false;

	month = $state(new Date(new Date().getFullYear(), new Date().getMonth(), 1));
	type = $state('');
	group = $state<Schemas['CategoryGroup'] | ''>('');
	categoryId = $state('');
	tagIds = $state<number[]>([]);
	search = $state('');

	items = $state<Schemas['TransactionRead'][]>([]);
	total = $state(0);
	loading = $state(true);
	error = $state('');

	startDay = $derived(this.app.ready ? this.app.settings.period_start_day : undefined);
	categories = $derived(this.app.categories);
	tags = $derived(this.app.tags);
	bounds = $derived(getPeriodBounds(this.month, this.app.settings.period_start_day));

	filteredItems = $derived.by(() => {
		if (!this.group) return this.items;
		return this.items.filter((t) => this.categoryById(t.category_id)?.group === this.group);
	});

	groups = $derived(
		Object.entries(Object.groupBy(this.filteredItems, (t) => new Date(t.date).toDateString()))
	);

	monthTitle = $derived.by(() => {
		const raw = this.month.toLocaleDateString('ru-RU', { month: 'long', year: 'numeric' });
		return raw.charAt(0).toUpperCase() + raw.slice(1).replace(/\s*г\.?$/, '');
	});

	activeFiltersCount = $derived(
		[this.type, this.group, this.categoryId].filter(Boolean).length + this.tagIds.length
	);

	#request = 0;
	#query = '';

	constructor() {
		$effect(() => {
			if (!this.app.ready) return;
			if (!this.#initializedMonth) {
				this.#initializedMonth = true;
				this.month = getInitialPeriodMonth(this.app.settings.period_start_day);
			}

			const { start, end } = this.bounds;
			const params = new URLSearchParams({
				date_from: start.toISOString(),
				date_to: end.toISOString(),
				limit: '50'
			});
			if (this.type) params.set('type', this.type);
			if (this.group) params.set('group', this.group);
			if (this.categoryId) params.set('category_id', this.categoryId);
			for (const id of this.tagIds) {
				params.append('tag_ids', String(id));
			}
			if (this.search.trim()) params.set('search', this.search.trim());

			this.#query = params.toString();
			this.#request++;
			this.loading = true;
			const timer = setTimeout(() => {
				void this.load(0);
			}, 250);
			return () => clearTimeout(timer);
		});

		$effect(() => {
			if (!this.app.ready) return;
			return createPoller(this.refreshSilent, 4000);
		});
	}

	shiftMonth = (n: number) =>
		(this.month = new Date(this.month.getFullYear(), this.month.getMonth() + n, 1));

	categoryById = (id: number) => this.app.categoryById(id);
	categoryName = (id: number) => this.app.categoryById(id)?.name ?? '—';
	tagName = (id: number) => this.app.tagById(id)?.name ?? '—';

	toggleTag = (id: number) => {
		if (this.tagIds.includes(id)) {
			this.tagIds = this.tagIds.filter((t) => t !== id);
		} else {
			this.tagIds = [...this.tagIds, id];
		}
	};

	reload = () => {
		void this.load(0);
	};

	resetFilters = () => {
		this.type = '';
		this.group = '';
		this.categoryId = '';
		this.tagIds = [];
		this.search = '';
	};

	#fail(e: unknown) {
		this.error = e instanceof Error ? e.message : 'Ошибка';
	}

	load = async (offset: number) => {
		const id = ++this.#request;
		this.loading = true;
		this.error = '';
		try {
			const page = await api<Schemas['TransactionPage']>(
				`/transactions?${this.#query}&offset=${offset}`
			);
			if (id !== this.#request) return;
			this.items = offset ? [...this.items, ...page.items] : page.items;
			this.total = page.total;
		} catch (e) {
			if (id !== this.#request) return;
			if (!offset) this.items = [];
			this.#fail(e);
		}
		this.loading = false;
	};

	remove = async (id: number) => {
		try {
			await api(`/transactions/${id}`, { method: 'DELETE' });
			this.reload();
			toast.success('Операция удалена');
		} catch (e) {
			const msg = e instanceof Error ? e.message : 'Не удалось удалить операцию';
			toast.error(msg);
			this.#fail(e);
		}
	};

	refreshSilent = async () => {
		if (this.loading || !this.#query) return;
		const id = ++this.#request;
		const limit = Math.max(50, this.items.length);
		const query = this.#query.replace(/(?:^|&)limit=\d+/, (m) =>
			m.startsWith('&') ? `&limit=${limit}` : `limit=${limit}`
		);

		try {
			const page = await api<Schemas['TransactionPage']>(`/transactions?${query}&offset=0`);
			if (id !== this.#request) return;
			this.items = page.items;
			this.total = page.total;
		} catch {
			// В фоне не мигаем ошибкой и не очищаем текущий список
		}
	};
}
