<script lang="ts">
	import { Keyboard, X } from '@lucide/svelte';
	import { Button } from '#lib/components/ui/button/index.js';

	let { open = $bindable(false) }: { open: boolean } = $props();

	const sections = [
		{
			title: 'Действия',
			items: [
				{ keys: ['N'], label: 'Новая операция' },
				{ keys: ['⌘', 'B'], label: 'Свернуть или развернуть меню' },
				{ keys: ['?'], label: 'Показать эту шпаргалку' }
			]
		},
		{
			title: 'Навигация',
			items: [
				{ keys: ['G', 'D'], label: 'Главная' },
				{ keys: ['G', 'T'], label: 'Операции' },
				{ keys: ['G', 'A'], label: 'Аналитика' },
				{ keys: ['G', 'L'], label: 'Лимит' },
				{ keys: ['G', 'C'], label: 'Категории' },
				{ keys: ['G', 'S'], label: 'Настройки' }
			]
		}
	];
</script>

{#if open}
	<div
		class="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4 backdrop-blur-xs"
		role="dialog"
		aria-modal="true"
		aria-labelledby="shortcuts-title"
		tabindex="-1"
		onclick={(e) => e.target === e.currentTarget && (open = false)}
		onkeydown={(e) => e.key === 'Escape' && (open = false)}
	>
		<div class="w-full max-w-md rounded-xl border border-border bg-card p-5 shadow-xl">
			<div class="flex items-center justify-between gap-2 pb-3">
				<h2 id="shortcuts-title" class="flex items-center gap-2 text-base font-semibold">
					<Keyboard class="size-5 text-primary" aria-hidden="true" />
					<span>Горячие клавиши</span>
				</h2>
				<Button
					type="button"
					variant="ghost"
					size="icon"
					class="size-8 text-muted-foreground hover:text-foreground"
					aria-label="Закрыть"
					onclick={() => (open = false)}
				>
					<X class="size-4" />
				</Button>
			</div>

			<div class="grid gap-4 border-t border-border pt-3.5">
				{#each sections as section (section.title)}
					<div class="grid gap-2">
						<p class="text-xs font-medium text-muted-foreground">{section.title}</p>
						<div class="grid gap-1.5">
							{#each section.items as item (item.label)}
								<div class="flex items-center justify-between gap-3 py-1 text-sm">
									<span class="text-foreground">{item.label}</span>
									<div class="flex items-center gap-1">
										{#each item.keys as k, idx (idx)}
											{#if idx > 0}
												<span class="text-xs text-muted-foreground">затем</span>
											{/if}
											<kbd
												class="inline-flex min-w-6 items-center justify-center rounded-md border border-border bg-muted px-1.5 py-0.5 font-mono text-xs font-medium text-foreground shadow-2xs"
											>
												{k}
											</kbd>
										{/each}
									</div>
								</div>
							{/each}
						</div>
					</div>
				{/each}
			</div>
		</div>
	</div>
{/if}
