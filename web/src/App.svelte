<script lang="ts">
  import { Router } from 'sv-router';
  import './router';
  import { accessToken } from '$lib/stores/auth';
  import { logout } from '$lib/api/auth';
</script>

<div class="min-h-screen">
  <header class="navbar bg-base-100 border-b border-base-300">
    <div
      class="mx-auto flex w-full max-w-3xl items-center justify-between px-4"
    >
      <a href="/" class="text-lg font-semibold text-primary">Spendlog</a>
      <nav class="flex gap-2">
        {#if $accessToken}
          <a href="/" class="btn btn-ghost btn-sm">Главная</a>
          <a href="/transactions" class="btn btn-ghost btn-sm">Операции</a>
          <a href="/categories" class="btn btn-ghost btn-sm">Категории</a>
          <button class="btn btn-ghost btn-sm" onclick={logout}>Выйти</button>
        {:else}
          <a href="/login" class="btn btn-ghost btn-sm">Вход</a>
          <a href="/register" class="btn btn-ghost btn-sm">Регистрация</a>
        {/if}
      </nav>
    </div>
  </header>

  <main class="mx-auto max-w-3xl p-4">
    <Router />
  </main>
</div>
