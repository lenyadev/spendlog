<script lang="ts">
	import { Compass } from '@lucide/svelte';
	import EmptyState from '#components/EmptyState.svelte';
	import { Button } from '#lib/components/ui/button/index.js';
	import { resolve } from '$app/paths';
</script>

<EmptyState
	icon={Compass}
	title="Страница не найдена"
	description="Такого адреса нет. Возможно, ссылка устарела или в ней опечатка."
>
	<Button href={resolve('/')}>На главную</Button>
</EmptyState>
