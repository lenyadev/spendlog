<script lang="ts">
	import Skeleton from './Skeleton.svelte';

	interface Props {
		variant?: 'dashboard' | 'table' | 'cards';
	}

	let { variant = 'dashboard' }: Props = $props();
</script>

{#if variant === 'dashboard'}
	<div class="flex flex-col gap-7">
		<div class="grid grid-cols-3 gap-5">
			{#each [0, 1, 2] as i (i)}
				<div class="apple-glass flex flex-col gap-4 rounded-2xl p-6">
					<div class="flex items-center gap-3">
						<Skeleton class="size-10 rounded-full" />
						<Skeleton class="h-4 w-24" />
					</div>
					<Skeleton class="h-8 w-40" />
				</div>
			{/each}
		</div>

		<div class="grid grid-cols-[1.15fr_1fr] gap-5">
			<div class="apple-glass flex flex-col gap-4 rounded-2xl p-7">
				<Skeleton class="h-7 w-52" />
				{#each [0, 1, 2] as i (i)}
					<Skeleton class="h-20 w-full rounded-xl" />
				{/each}
			</div>

			<div class="apple-glass flex flex-col gap-4 rounded-2xl p-7">
				<Skeleton class="h-7 w-44" />
				{#each [0, 1, 2, 3, 4] as i (i)}
					<div class="flex items-center justify-between gap-4 py-1.5">
						<div class="flex items-center gap-3">
							<Skeleton class="size-9.5 rounded-xl" />
							<div class="flex flex-col gap-1.5">
								<Skeleton class="h-4 w-36" />
								<Skeleton class="h-3.5 w-24" />
							</div>
						</div>
						<Skeleton class="h-5 w-24" />
					</div>
				{/each}
			</div>
		</div>
	</div>
{:else if variant === 'table'}
	<div class="apple-glass overflow-hidden rounded-2xl">
		<div class="border-b border-foreground/8 px-6 py-4">
			<Skeleton class="h-5 w-full max-w-xl" />
		</div>
		{#each [0, 1, 2, 3, 4, 5] as i (i)}
			<div
				class="flex items-center justify-between gap-4 border-b border-foreground/6 px-6 py-4 last:border-b-0"
			>
				<div class="flex items-center gap-4">
					<Skeleton class="h-4 w-12" />
					<Skeleton class="h-4 w-48" />
					<Skeleton class="h-4 w-28" />
				</div>
				<Skeleton class="h-5 w-24" />
			</div>
		{/each}
	</div>
{:else}
	<div class="flex flex-col gap-4">
		{#each [0, 1, 2] as i (i)}
			<div class="apple-glass flex items-center justify-between gap-6 rounded-2xl p-6">
				<div class="flex items-center gap-3.5">
					<Skeleton class="size-10 rounded-xl" />
					<div class="flex flex-col gap-2">
						<Skeleton class="h-5 w-44" />
						<Skeleton class="h-4 w-32" />
					</div>
				</div>
				<Skeleton class="h-3 flex-1 rounded-full" />
				<Skeleton class="h-10 w-28 rounded-xl" />
			</div>
		{/each}
	</div>
{/if}
