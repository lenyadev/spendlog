export function buildQuery(
	params: Record<string, string | number | boolean | undefined | (string | number)[]>
): string {
	const search = new URLSearchParams();
	for (const [key, value] of Object.entries(params)) {
		if (value === undefined || value === '') continue;
		if (Array.isArray(value)) {
			for (const v of value) {
				search.append(key, String(v));
			}
		} else {
			search.set(key, String(value));
		}
	}
	const query = search.toString();
	return query ? `?${query}` : '';
}
