import { onMount } from 'svelte';
import { api, type Schemas } from '#lib/api/client.js';
import { useAppState } from '#lib/shared/state/app.svelte.js';
import { toast } from '#lib/shared/state/toast.svelte.js';

export interface TelegramNotificationSettings {
	timezone: string;
	notify_time: string; // "HH:MM:SS" или "HH:MM"
	daily_summary_enabled: boolean;
	weekly_summary_enabled: boolean;
	empty_day_reminder_enabled: boolean;
	recurring_reminder_enabled: boolean;
	limit_warning_enabled: boolean;
}

export class SettingsState {
	app = useAppState();

	user = $state<Schemas['UserRead'] | null>(null);
	templates = $state<Schemas['TemplateRead'][]>([]);
	recurring = $state<Schemas['RecurringPaymentRead'][]>([]);
	telegramStatus = $state<Schemas['TelegramStatusResponse']>({ linked: false, username: null });
	telegramCode = $state<Schemas['LinkCodeResponse'] | null>(null);
	telegramNotifications = $state<TelegramNotificationSettings | null>(null);
	telegramNotificationsLoading = $state(false);

	loading = $state(true);
	error = $state('');

	constructor() {
		onMount(() => void this.load());
	}

	load = async () => {
		this.loading = true;
		this.error = '';
		try {
			const [user, templates, recurring, telegramStatus] = await Promise.all([
				api<Schemas['UserRead']>('/auth/me').catch(() => null),
				api<Schemas['TemplateRead'][]>('/templates').catch(() => [] as Schemas['TemplateRead'][]),
				api<Schemas['RecurringPaymentRead'][]>('/recurring-payments').catch(
					() => [] as Schemas['RecurringPaymentRead'][]
				),
				api<Schemas['TelegramStatusResponse']>('/telegram/status').catch(() => ({
					linked: false,
					username: null
				}))
			]);
			this.user = user;
			this.templates = templates;
			this.recurring = recurring;
			this.telegramStatus = telegramStatus;
		} catch (e) {
			this.error = e instanceof Error ? e.message : 'Ошибка загрузки настроек';
		} finally {
			this.loading = false;
		}
	};

	// --- Категории ---
	createCategory = async (payload: Schemas['CategoryCreate']) => {
		try {
			await api('/categories', { method: 'POST', body: JSON.stringify(payload) });
			await this.app.reloadCategories();
			toast.success('Категория добавлена');
		} catch (e) {
			toast.error(e instanceof Error ? e.message : 'Не удалось создать категорию');
			throw e;
		}
	};

	updateCategory = async (id: number, payload: Schemas['CategoryUpdate']) => {
		try {
			await api(`/categories/${id}`, { method: 'PUT', body: JSON.stringify(payload) });
			await this.app.reloadCategories();
			toast.success('Категория обновлена');
		} catch (e) {
			toast.error(e instanceof Error ? e.message : 'Не удалось обновить категорию');
			throw e;
		}
	};

	deleteCategory = async (id: number) => {
		try {
			await api(`/categories/${id}`, { method: 'DELETE' });
			await this.app.reloadCategories();
			toast.success('Категория удалена');
		} catch (e) {
			toast.error(e instanceof Error ? e.message : 'Не удалось удалить категорию');
		}
	};

	// --- Теги ---
	createTag = async (name: string) => {
		try {
			await api('/tags', { method: 'POST', body: JSON.stringify({ name }) });
			await this.app.reloadTags();
			toast.success('Тег добавлен');
		} catch (e) {
			toast.error(e instanceof Error ? e.message : 'Не удалось создать тег');
			throw e;
		}
	};

	updateTag = async (id: number, name: string) => {
		try {
			await api(`/tags/${id}`, { method: 'PATCH', body: JSON.stringify({ name }) });
			await this.app.reloadTags();
			toast.success('Тег обновлён');
		} catch (e) {
			toast.error(e instanceof Error ? e.message : 'Не удалось обновить тег');
			throw e;
		}
	};

	deleteTag = async (id: number) => {
		try {
			await api(`/tags/${id}`, { method: 'DELETE' });
			await this.app.reloadTags();
			toast.success('Тег удалён');
		} catch (e) {
			toast.error(e instanceof Error ? e.message : 'Не удалось удалить тег');
		}
	};

	// --- Шаблоны ---
	createTemplate = async (payload: Schemas['TemplateCreate']) => {
		try {
			const created = await api<Schemas['TemplateRead']>('/templates', {
				method: 'POST',
				body: JSON.stringify(payload)
			});
			this.templates = [...this.templates, created];
			toast.success('Шаблон создан');
		} catch (e) {
			toast.error(e instanceof Error ? e.message : 'Не удалось создать шаблон');
			throw e;
		}
	};

	deleteTemplate = async (id: number) => {
		try {
			await api(`/templates/${id}`, { method: 'DELETE' });
			this.templates = this.templates.filter((t) => t.id !== id);
			toast.success('Шаблон удалён');
		} catch (e) {
			toast.error(e instanceof Error ? e.message : 'Не удалось удалить шаблон');
		}
	};

	// --- Регулярные платежи ---
	createRecurring = async (payload: Schemas['RecurringPaymentCreate']) => {
		try {
			const created = await api<Schemas['RecurringPaymentRead']>('/recurring-payments', {
				method: 'POST',
				body: JSON.stringify(payload)
			});
			this.recurring = [...this.recurring, created];
			toast.success('Регулярный платёж создан');
		} catch (e) {
			toast.error(e instanceof Error ? e.message : 'Не удалось создать платёж');
			throw e;
		}
	};

	toggleRecurring = async (item: Schemas['RecurringPaymentRead']) => {
		try {
			const updated = await api<Schemas['RecurringPaymentRead']>(`/recurring-payments/${item.id}`, {
				method: 'PUT',
				body: JSON.stringify({ is_active: !item.is_active })
			});
			this.recurring = this.recurring.map((r) => (r.id === item.id ? updated : r));
			toast.success(updated.is_active ? 'Автоплатёж включён' : 'Автоплатёж на паузе');
		} catch (e) {
			toast.error(e instanceof Error ? e.message : 'Не удалось изменить статус платежа');
		}
	};

	deleteRecurring = async (id: number) => {
		try {
			await api(`/recurring-payments/${id}`, { method: 'DELETE' });
			this.recurring = this.recurring.filter((r) => r.id !== id);
			toast.success('Регулярный платёж удалён');
		} catch (e) {
			toast.error(e instanceof Error ? e.message : 'Не удалось удалить платёж');
		}
	};

	createDefaultCategories = async () => {
		const defaults: Schemas['CategoryCreate'][] = [
			{ name: 'Продукты', group: 'needs', icon: 'food' },
			{ name: 'Жильё и коммуналка', group: 'needs', icon: 'housing' },
			{ name: 'Транспорт', group: 'needs', icon: 'transport' },
			{ name: 'Здоровье и аптека', group: 'needs', icon: 'health' },
			{ name: 'Связь и интернет', group: 'needs', icon: 'telecom' },
			{ name: 'Кафе и рестораны', group: 'wants', icon: 'food' },
			{ name: 'Покупки', group: 'wants', icon: 'shopping' },
			{ name: 'Развлечения', group: 'wants', icon: 'entertainment' },
			{ name: 'Одежда', group: 'wants', icon: 'clothes' },
			{ name: 'Путешествия', group: 'wants', icon: 'travel' },
			{ name: 'Накопления', group: 'future', icon: 'savings' },
			{ name: 'Зарплата', group: null, icon: 'salary' }
		];

		const existingNames = new Set(this.app.categories.map((c) => c.name.trim().toLowerCase()));
		const toCreate = defaults.filter((item) => !existingNames.has(item.name.toLowerCase()));

		if (toCreate.length === 0) {
			toast.push('Все базовые категории уже добавлены', 'info');
			return;
		}

		try {
			await Promise.all(
				toCreate.map((payload) =>
					api('/categories', { method: 'POST', body: JSON.stringify(payload) })
				)
			);
			await this.app.reloadCategories();
			toast.success(`Добавлено базовых категорий: ${toCreate.length}`);
		} catch (e) {
			toast.error(e instanceof Error ? e.message : 'Не удалось добавить категории');
		}
	};

	// --- Telegram ---
	generateTelegramCode = async () => {
		try {
			this.telegramCode = await api<Schemas['LinkCodeResponse']>('/telegram/link-code', {
				method: 'POST'
			});
		} catch (e) {
			toast.error(e instanceof Error ? e.message : 'Не удалось сгенерировать код');
		}
	};

	unlinkTelegram = async () => {
		try {
			await api('/telegram/link', { method: 'DELETE' });
			this.telegramStatus = { linked: false, username: null };
			this.telegramCode = null;
			this.telegramNotifications = null;
			toast.success('Telegram отвязан');
		} catch (e) {
			toast.error(e instanceof Error ? e.message : 'Не удалось отвязать Telegram');
		}
	};

	loadTelegramNotifications = async () => {
		if (!this.telegramStatus.linked) {
			this.telegramNotifications = null;
			return;
		}
		this.telegramNotificationsLoading = true;
		try {
			this.telegramNotifications =
				await api<TelegramNotificationSettings>('/telegram/notifications');
		} catch {
			// игнорируем, если чат не привязан
		} finally {
			this.telegramNotificationsLoading = false;
		}
	};

	updateTelegramNotifications = async (patch: Partial<TelegramNotificationSettings>) => {
		const prev = this.telegramNotifications;
		if (prev) {
			this.telegramNotifications = { ...prev, ...patch };
		}
		try {
			this.telegramNotifications = await api<TelegramNotificationSettings>(
				'/telegram/notifications',
				{
					method: 'PATCH',
					body: JSON.stringify(patch)
				}
			);
			toast.success('Настройки уведомлений сохранены');
		} catch (e) {
			this.telegramNotifications = prev;
			toast.error(e instanceof Error ? e.message : 'Не удалось сохранить настройки');
		}
	};
}
