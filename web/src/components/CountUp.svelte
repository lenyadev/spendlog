<script lang="ts">
  import { Tween } from 'svelte/motion';
  import { cubicOut } from 'svelte/easing';
  import { dur } from '$lib/motion';
  import { formatMoney, fromCents, toCents } from '$lib/money';

  type Props = { value: string };
  let { value }: Props = $props();

  const tween = new Tween(0, { duration: dur(700), easing: cubicOut });

  // анимируем целые копейки; Number здесь только для кадров анимации, не для хранения денег
  $effect(() => {
    tween.set(Number(toCents(value)));
  });

  const shown = $derived(fromCents(BigInt(Math.round(tween.current))));
</script>

{formatMoney(shown)}
