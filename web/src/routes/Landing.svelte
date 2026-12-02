<script lang="ts">
  import Logo from '$components/Logo.svelte';
  import { Button } from '$lib/components/ui/button';
  import { Card } from '$lib/components/ui/card';
  import { Wallet, Gauge, PieChart } from '@lucide/svelte';

  const features = [
    {
      icon: Wallet,
      title: 'Доходы и расходы',
      text: 'Фиксируйте траты и поступления в пару кликов — журнал держит всё в порядке.',
    },
    {
      icon: Gauge,
      title: 'Лимит на месяц',
      text: 'Задайте лимит: при превышении сумма подсветится, и вы заметите это раньше, чем банк.',
    },
    {
      icon: PieChart,
      title: 'Отчёты по категориям',
      text: 'Смотрите, куда на самом деле уходят деньги, в разбивке по категориям.',
    },
  ];
</script>

<svelte:head>
  <title>Spendlog — учёт личных финансов</title>
  <meta
    name="description"
    content="Спокойный учёт доходов и расходов, лимиты и отчёты по категориям."
  />
</svelte:head>

<div
  class="flex w-full flex-1 flex-col items-center justify-center px-4 py-16 sm:py-24"
>
  <!-- HERO -->
  <section class="flex w-full max-w-3xl flex-col items-center text-center">
    <div class="rise flex items-center justify-center gap-3">
      <div
        class="flex h-12 w-12 items-center justify-center rounded-xl border border-primary/20 bg-primary/10 shadow-[inset_0_1px_0_rgba(255,255,255,0.1)] backdrop-blur-sm"
      >
        <Logo class="h-7 w-7 text-primary" />
      </div>
      <span class="text-2xl font-bold tracking-tight text-foreground">
        Spendlog
      </span>
    </div>

    <h1
      class="rise mt-8 w-full text-balance text-3xl font-semibold leading-tight tracking-tight text-foreground sm:text-5xl [animation-delay:80ms]"
    >
      Отдохните от бюджета.
      <span class="mt-3 block">
        <span class="text-primary">Spendlog</span> возьмёт его на себя.
      </span>
    </h1>

    <p
      class="rise mt-6 w-full max-w-xl text-balance text-base text-muted-foreground sm:text-lg [animation-delay:160ms]"
    >
      Один журнал для доходов и расходов: лимиты, категории и отчёты — без
      таблиц и ручных подсчётов.
    </p>

    <!-- КНОПКИ -->
    <div
      class="rise mt-10 flex flex-wrap justify-center gap-4 [animation-delay:240ms]"
    >
      <Button
        href="/register"
        class="group relative h-12 overflow-hidden border border-primary/50 px-8 text-base shadow-[0_0_20px_-5px_var(--primary)] transition-all duration-300 hover:-translate-y-1 hover:shadow-[0_0_30px_-2px_var(--primary)]"
      >
        <div
          class="absolute inset-0 bg-gradient-to-b from-white/20 to-transparent opacity-0 transition-opacity duration-300 group-hover:opacity-100"
        ></div>
        <span class="relative">Начать</span>
      </Button>

      <Button
        href="/login"
        variant="outline"
        class="h-12 border-border/50 bg-background/60 px-8 text-base backdrop-blur-md transition-all duration-300 hover:-translate-y-1 hover:border-primary/50 hover:bg-primary/5"
      >
        Войти
      </Button>
    </div>
  </section>

  <!-- СЕТКА КАРТОЧЕК -->
  <section class="mt-24 grid w-full max-w-5xl gap-6 sm:grid-cols-3">
    {#each features as { icon: Icon, title, text }, i}
      <Card
        class="rise group flex h-full flex-col items-center border-border/40 bg-card/40 p-8 text-center backdrop-blur-md transition-all duration-300 hover:-translate-y-1 hover:border-primary/30 hover:bg-card/60 hover:shadow-2xl hover:shadow-primary/5"
        style="animation-delay: {320 + i * 80}ms"
      >
        <div
          class="mb-6 flex h-14 w-14 items-center justify-center rounded-2xl border border-primary/10 bg-primary/10 text-primary shadow-[inset_0_1px_0_rgba(255,255,255,0.1)] transition-colors duration-300 group-hover:bg-primary/20 group-hover:text-primary"
        >
          <Icon class="h-7 w-7" />
        </div>

        <h2 class="text-xl font-semibold text-card-foreground">{title}</h2>
        <p class="mt-3 text-base leading-relaxed text-muted-foreground">
          {text}
        </p>
      </Card>
    {/each}
  </section>

  <!-- ФУТЕР -->
  <footer
    class="rise mt-24 text-center text-sm text-muted-foreground [animation-delay:560ms]"
  >
    Учебный проект: FastAPI, PostgreSQL, Svelte 5
    <span class="mx-1">·</span>
    <a
      href="https://github.com/lenyadev/spendlog"
      target="_blank"
      rel="noopener noreferrer"
      class="underline underline-offset-2 transition-colors hover:text-primary"
    >
      Репозиторий на Github
    </a>
  </footer>
</div>
