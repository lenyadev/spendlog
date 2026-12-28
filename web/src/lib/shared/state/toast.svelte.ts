export type ToastTone = 'success' | 'error' | 'info';

export interface ToastItem {
	id: number;
	tone: ToastTone;
	message: string;
}

const MAX_TOASTS = 3;

class ToastStore {
	items = $state<ToastItem[]>([]);
	#nextId = 1;
	#timers = new Map<number, ReturnType<typeof setTimeout>>();

	push(message: string, tone: ToastTone = 'info', duration = 3200) {
		const id = this.#nextId++;

		// Убираем дубликат с таким же текстом и ограничиваем стек до MAX_TOASTS
		const filtered = this.items.filter((item) => item.message !== message);
		const removed = filtered.slice(0, Math.max(0, filtered.length - (MAX_TOASTS - 1)));
		for (const item of removed) {
			this.#clearTimer(item.id);
		}

		this.items = [...filtered.slice(-(MAX_TOASTS - 1)), { id, tone, message }];

		if (duration > 0) {
			const timer = setTimeout(() => this.dismiss(id), duration);
			this.#timers.set(id, timer);
		}
	}

	success(message: string) {
		this.push(message, 'success', 3000);
	}

	error(message: string) {
		this.push(message, 'error', 4500);
	}

	dismiss(id: number) {
		this.#clearTimer(id);
		this.items = this.items.filter((item) => item.id !== id);
	}

	#clearTimer(id: number) {
		const timer = this.#timers.get(id);
		if (timer) {
			clearTimeout(timer);
			this.#timers.delete(id);
		}
	}
}

export const toast = new ToastStore();
