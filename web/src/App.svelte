<script lang="ts">
  import { Router } from 'sv-router';
  import { route } from './router';
  import {
    ArrowLeftRight,
    LayoutGrid,
    LogOut,
    Menu,
    X,
    Gauge,
    ChartColumn,
    House,
  } from '@lucide/svelte';
  import { Button } from '$lib/components/ui/button';
  import { accessToken } from '$lib/stores/auth';
  import { logout } from '$lib/api/auth';
  import Logo from '$components/Logo.svelte';
  import ThemeToggle from '$components/ThemeToggle.svelte';
  import { Toaster } from '$lib/components/ui/sonner';
  import { pageTitle } from '$lib/titles';

  const nav = [
    { href: '/', label: 'Главная', icon: House },
    { href: '/transactions', label: 'Операции', icon: ArrowLeftRight },
    { href: '/categories', label: 'Категории', icon: LayoutGrid },
    { href: '/limit', label: 'Лимит', icon: Gauge },
    { href: '/reports', label: 'Отчёты', icon: ChartColumn },
  ];

  let menuOpen = $state(false);

  const isActive = (href: string) =>
    href === '/' ? route.pathname === '/' : route.pathname.startsWith(href);

  // мобильное меню закрывается при любом переходе
  $effect(() => {
    if (route.pathname) menuOpen = false;
    document.title = pageTitle(route.pathname);
  });
</script>

{#snippet navLinks()}
  <nav class="grid gap-1" aria-label="Основное меню">
    {#each nav as item (item.href)}
      <a
        href={item.href}
        aria-current={isActive(item.href) ? 'page' : undefined}
        class="flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors {isActive(
          item.href,
        )
          ? 'bg-primary/10 text-primary'
          : 'text-muted-foreground hover:bg-muted hover:text-foreground'}"
      >
        <item.icon class="size-5" />
        {item.label}
      </a>
    {/each}
  </nav>
{/snippet}

<div class="bg-background min-h-screen md:flex">
  {#if $accessToken}
    <aside
      aria-label="Боковое меню"
      class="bg-card hidden w-60 flex-col overflow-y-auto border-r p-4 md:fixed md:inset-y-0 md:left-0 md:flex"
    >
      <a
        href="/"
        class="text-primary mb-6 flex items-center gap-2 px-3 text-xl font-semibold"
      >
        <Logo class="size-6" />
        Spendlog
      </a>
      {@render navLinks()}
      <div class="mt-auto grid gap-1">
        <ThemeToggle labeled />
        <Button
          variant="ghost"
          class="text-muted-foreground justify-start gap-3"
          onclick={logout}
        >
          <LogOut class="size-5" />
          Выйти
        </Button>
      </div>
    </aside>
  {/if}

  <div class="min-w-0 flex-1 {$accessToken ? 'md:pl-60' : ''}">
    <header
      class="bg-card flex h-14 items-center justify-between border-b px-4 {$accessToken
        ? 'md:hidden'
        : ''}"
    >
      <a
        href="/"
        class="text-primary flex items-center gap-2 text-lg font-semibold"
      >
        <Logo class="size-5" />
        Spendlog
      </a>
      {#if $accessToken}
        <div class="flex items-center gap-1">
          <ThemeToggle />
          {#if $accessToken}
            <Button
              variant="ghost"
              size="icon"
              aria-label="Меню"
              aria-expanded={menuOpen}
              aria-controls="mobile-menu"
              onclick={() => (menuOpen = !menuOpen)}
            >
              {#if menuOpen}<X class="size-5" />{:else}<Menu
                  class="size-5"
                />{/if}
            </Button>
          {:else}
            <nav class="flex gap-1">
              <Button variant="ghost" size="sm" href="/login">Вход</Button>
              <Button variant="ghost" size="sm" href="/register">
                Регистрация
              </Button>
            </nav>
          {/if}
        </div>
      {/if}
    </header>

    {#if $accessToken && menuOpen}
      <div id="mobile-menu" class="bg-card grid gap-2 border-b p-4 md:hidden">
        {@render navLinks()}
        <Button
          variant="ghost"
          class="text-muted-foreground justify-start gap-3"
          onclick={logout}
        >
          <LogOut class="size-5" />
          Выйти
        </Button>
      </div>
    {/if}

    <main class="mx-auto max-w-5xl p-4 md:p-8">
      <Router />
    </main>
  </div>
</div>

<Toaster richColors position="bottom-right" />
