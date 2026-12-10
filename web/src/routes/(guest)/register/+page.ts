import { getRegistrationStatus } from '#lib/api/auth.js';
import type { PageLoad } from './$types';

export const load: PageLoad = async ({ fetch }) => {
	try {
		const { enabled } = await getRegistrationStatus(fetch);
		return { registrationEnabled: enabled };
	} catch {
		return { registrationEnabled: true };
	}
};
