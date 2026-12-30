export function createPoller(refresh: () => Promise<void>, intervalMs = 4000): () => void {
	let inFlight = false;
	let stopped = false;

	const tick = async () => {
		if (stopped || inFlight || document.visibilityState !== 'visible') return;
		inFlight = true;
		try {
			await refresh();
		} finally {
			inFlight = false;
		}
	};

	const timer = setInterval(() => {
		void tick();
	}, intervalMs);

	const onVisibility = () => {
		if (document.visibilityState === 'visible') {
			void tick();
		}
	};

	document.addEventListener('visibilitychange', onVisibility);
	return () => {
		stopped = true;
		clearInterval(timer);
		document.removeEventListener('visibilitychange', onVisibility);
	};
}
