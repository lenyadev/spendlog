<script lang="ts">
  import { Router } from 'sv-router';
  import './router';
  import { accessToken } from '$lib/stores/auth';
  import { logout } from '$lib/api/auth';
  import { Button } from '$lib/components/ui/button';
</script>

<div class="bg-background min-h-screen">
  <header class="bg-card border-b">
    <div
      class="mx-auto flex h-14 w-full max-w-3xl items-center justify-between px-4"
    >
      <a href="/" class="text-primary text-lg font-semibold">Spendlog</a>
      <nav class="flex gap-1">
        {#if $accessToken}
          <Button variant="ghost" size="sm" href="/">Главная</Button>
          <Button variant="ghost" size="sm" href="/transactions">
            Операции
          </Button>
          <Button variant="ghost" size="sm" href="/categories">
            Категории
          </Button>
          <Button variant="ghost" size="sm" onclick={logout}>Выйти</Button>
        {:else}
          <Button variant="ghost" size="sm" href="/login">Вход</Button>
          <Button variant="ghost" size="sm" href="/register">
            Регистрация
          </Button>
        {/if}
      </nav>
    </div>
  </header>

  <main class="mx-auto max-w-3xl p-4">
    <Router />
  </main>
</div>
