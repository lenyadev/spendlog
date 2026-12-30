<script lang="ts">
	import { apiBlob, ApiError } from '#lib/api/client.js';
	import { Button } from '#lib/shared/ui/button/index.js';
	import * as Select from '#lib/shared/ui/select/index.js';

	type ExportFormat = 'xlsx' | 'pdf' | 'csv';

	const FORMAT_LABELS: Record<ExportFormat, string> = {
		xlsx: 'Excel (.xlsx)',
		pdf: 'PDF (.pdf)',
		csv: 'CSV (.csv)'
	};

	interface Props {
		month?: Date | null;
		dateFrom?: string | null;
		dateTo?: string | null;
	}

	let { month = null, dateFrom = null, dateTo = null }: Props = $props();

	let format = $state<ExportFormat>('xlsx');
	let loading = $state(false);
	let error = $state<string | null>(null);

	function formatLocalDate(d: Date): string {
		const y = d.getFullYear();
		const m = String(d.getMonth() + 1).padStart(2, '0');
		const day = String(d.getDate()).padStart(2, '0');
		return `${y}-${m}-${day}`;
	}

	function resolveRange(): { from?: string; to?: string } {
		if (dateFrom || dateTo) {
			return { from: dateFrom ?? undefined, to: dateTo ?? undefined };
		}
		if (month instanceof Date && !Number.isNaN(month.getTime())) {
			const firstDay = new Date(month.getFullYear(), month.getMonth(), 1);
			const lastDay = new Date(month.getFullYear(), month.getMonth() + 1, 0);
			return {
				from: formatLocalDate(firstDay),
				to: formatLocalDate(lastDay)
			};
		}
		return {};
	}

	async function handleExport() {
		loading = true;
		error = null;

		try {
			const params = new URLSearchParams({ format });
			const range = resolveRange();
			if (range.from) params.set('date_from', range.from);
			if (range.to) params.set('date_to', range.to);

			const { blob, filename } = await apiBlob(`/reports/export?${params.toString()}`);
			const url = URL.createObjectURL(blob);
			const a = document.createElement('a');
			a.href = url;
			a.download = filename ?? `spendlog-report.${format}`;
			a.click();
			URL.revokeObjectURL(url);
		} catch (e) {
			error = e instanceof ApiError ? e.message : 'Не удалось скачать отчёт';
		} finally {
			loading = false;
		}
	}
</script>

<div class="flex flex-col gap-1 xl:items-end">
	<div class="flex flex-wrap items-center gap-2">
		<Select.Root type="single" bind:value={format} disabled={loading}>
			<Select.Trigger
				class="h-10 w-36 rounded-full border-border/80 bg-card px-4 text-[15px] font-semibold text-foreground shadow-xs hover:bg-accent/50 dark:bg-card"
				aria-label="Формат отчёта"
			>
				{FORMAT_LABELS[format]}
			</Select.Trigger>

			<Select.Content class="rounded-2xl">
				<Select.Item class="font-medium" value="xlsx" label="Excel (.xlsx)">
					Excel (.xlsx)
				</Select.Item>
				<Select.Item class="font-medium" value="pdf" label="PDF (.pdf)">PDF (.pdf)</Select.Item>
				<Select.Item class="font-medium" value="csv" label="CSV (.csv)">CSV (.csv)</Select.Item>
			</Select.Content>
		</Select.Root>

		<Button variant="outline" onclick={handleExport} disabled={loading}>
			{loading ? 'Экспорт…' : 'Скачать отчёт'}
		</Button>
	</div>

	{#if error}
		<p class="text-xs text-destructive">{error}</p>
	{/if}
</div>
