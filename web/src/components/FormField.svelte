<script lang="ts">
  import { Input } from '$lib/components/ui/input';
  import { Label } from '$lib/components/ui/label';

  type Props = {
    label: string;
    name: string;
    type?: 'text' | 'email' | 'password';
    value?: string;
    error?: string;
    autocomplete?:
      'email' | 'username' | 'current-password' | 'new-password' | 'off';
  };

  let {
    label,
    name,
    type = 'text',
    value = $bindable(''),
    error = '',
    autocomplete = 'off',
  }: Props = $props();
</script>

<div class="grid gap-1.5">
  <Label for={name}>{label}</Label>
  <Input
    id={name}
    {name}
    {type}
    {autocomplete}
    aria-invalid={!!error}
    bind:value
  />
  {#if error}
    <p class="text-destructive text-sm">{error}</p>
  {/if}
</div>
