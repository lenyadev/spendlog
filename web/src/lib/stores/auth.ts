import { clearLastCategory } from '$lib/lastCategory';
import { writable } from 'svelte/store';

const STORAGE_KEY = 'spendlog_access_token';

function readToken(): string | null {
  try {
    return localStorage.getItem(STORAGE_KEY);
  } catch {
    return null;
  }
}

export const accessToken = writable<string | null>(readToken());

accessToken.subscribe((value) => {
  try {
    if (value) {
      localStorage.setItem(STORAGE_KEY, value);
    } else {
      localStorage.removeItem(STORAGE_KEY);
      clearLastCategory();
    }
  } catch {
    // Local storage is not accessible, working with memory only
  }
});
