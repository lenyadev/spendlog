import { redirect } from '@sveltejs/kit';
import { restoreSession } from '#lib/features/auth/session.ts';

export async function load({ url }) {
	if (url.pathname && !(await restoreSession())) redirect(307, '/login');
}
