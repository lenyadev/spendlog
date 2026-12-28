import { redirect } from '@sveltejs/kit';
import { landingSeen, restoreSession } from '#lib/features/auth/session.ts';

export async function load() {
	if (await restoreSession()) redirect(307, '/dashboard');
	redirect(307, landingSeen() ? '/login' : '/landing');
}
