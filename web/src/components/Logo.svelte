<script lang="ts">
  type Props = { class?: string };
  let { class: className = '' }: Props = $props();
</script>

<svg viewBox="0 0 32 32" class={className} aria-hidden="true">
  <rect width="32" height="32" rx="9" fill="currentColor" />
  <g class="fill-primary-foreground">
    <rect x="7" y="8.5" width="16" height="4.5" rx="2.25" />
    <rect x="9" y="14" width="16" height="4.5" rx="2.25" opacity="0.85" />
    <rect x="7" y="19.5" width="16" height="4.5" rx="2.25" opacity="0.7" />
  </g>
</svg>
