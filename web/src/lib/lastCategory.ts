const KEY = 'spendlog_last_category';

export function readLastCategory(): string {
  try {
    return localStorage.getItem(KEY) ?? '';
  } catch {
    return '';
  }
}

export function saveLastCategory(id: number | string): void {
  try {
    localStorage.setItem(KEY, String(id));
  } catch {
    // хранилище недоступно: просто не запоминаем
  }
}

export function clearLastCategory(): void {
  try {
    localStorage.removeItem(KEY);
  } catch {
    // ничего страшного
  }
}
