<script lang="ts">
  import FieldError from './FieldError.svelte';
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
    aria-describedby={error ? `${name}-error` : undefined}
    bind:value
  />
  <FieldError id="{name}-error" message={error} />
</div>
