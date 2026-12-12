<script lang="ts">
	import Alert from './Alert.svelte';
	import { Button } from '#lib/components/ui/button/index.js';
	import { Input } from '#lib/components/ui/input/index.js';
	import { ApiError, ValidationError } from '#lib/api/errors.js';
	import type { CategoryGroup } from '#lib/api/categories.js';
	import FieldError from './FieldError.svelte';
	import GroupSelect from './GroupSelect.svelte';

	type Props = { oncreate: (name: string, group: CategoryGroup | null) => Promise<void> };
	let { oncreate }: Props = $props();

	let name = $state('');
	let group = $state<CategoryGroup | ''>('');
	let busy = $state(false);
	let formError = $state('');
	let fieldErrors = $state<Record<string, string>>({});

	async function handleSubmit(event: SubmitEvent) {
		event.preventDefault();
		formError = '';
		fieldErrors = {};
		busy = true;
		try {
			await oncreate(name.trim(), group || null);
			name = '';
			group = '';
		} catch (e) {
			if (e instanceof ValidationError) {
				fieldErrors = e.fields;
			} else if (e instanceof ApiError && e.status === 409) {
				formError = 'Категория с таким названием уже есть';
			} else {
				formError = 'Не удалось создать категорию';
			}
		} finally {
			busy = false;
		}
	}
</script>

<form class="grid gap-2" onsubmit={handleSubmit}>
	<div class="flex flex-col items-stretch gap-2 sm:flex-row sm:items-start">
		<div class="grid min-w-0 flex-1 gap-1">
			<Input
				name="name"
				placeholder="Новая категория"
				aria-label="Название новой категории"
				aria-invalid={!!fieldErrors.name}
				bind:value={name}
				aria-describedby={fieldErrors.name ? 'category-name-error' : undefined}
			/>
			<FieldError id="category-name-error" message={fieldErrors.name} />
		</div>
		<div class="flex items-center gap-2">
			<GroupSelect bind:value={group} triggerClass="min-w-0 flex-1 sm:w-[155px] sm:flex-none" />
			<Button type="submit" disabled={busy} class="shrink-0">
				{busy ? 'Добавление...' : 'Добавить'}
			</Button>
		</div>
	</div>
	<Alert message={formError} />
</form>
