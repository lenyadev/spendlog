<script lang="ts">
  import { Wallet, Gauge, PieChart } from '@lucide/svelte';
  import { Card } from '$lib/components/ui/card';
  import { Button } from '$lib/components/ui/button';
  import Logo from '$components/Logo.svelte';

  const features = [
    {
      icon: Wallet,
      title: 'Доходы и расходы',
      text: 'Записывайте траты и поступления за пару секунд - всё в одном журнале.',
    },
    {
      icon: Gauge,
      title: 'Лимит на месяц',
      text: 'Задайте месячный лимит: при превышении сумма мягко подсветится цветом',
    },
    {
      icon: PieChart,
      title: 'Отчёты по категориям',
      text: 'Смотрите, куда уходят деньги, в разбивке по категориям',
    },
  ];
</script>

<svelte:head>
  <title>Spendlog - учёт личных финансов</title>
  <meta
    name="description"
    content="Спокойный учет доходов и расходов, лимиты и отчёты по категориям."
  />
</svelte:head>

<main class="mx-auto max-w-5xl px-4 py-16 sm:py-24">
  <section class="mx-auto max-w-2xl text-center">
    <div class="rise flex justify-center">
      <Logo class="h-12 w-12 text-primary" />
    </div>

    <h1
      class="rise mt-6 text-3xl font-semibold tracking-tight text-foreground sm:text-4xl [animation-delay:80ms]"
    >
      Отдохните от бюджета.
      <span class="text-primary">Spendlog</span>
      возьмёт его на себя.
    </h1>

    <p
      class="rise mt-4 text-base text-muted-foreground sm-text-lg [animation-delay:160ms]"
    >
      Спокойный учёт личных финансов: доходы, расходы, лимиты и отчёты - в одном
      месте.
    </p>

    <div
      class="rise mt-8 flex flex-wrap justify-center gap-3 [animation-delay:240ms]"
    >
      <Button href="/register">Начать</Button>
      <Button href="/login">Войти</Button>
    </div>
  </section>

  <section class="mt-16 grid gap-4 sm:grid-cols-3">
    {#each features as { icon: Icon, title, text }, i}
      <Card class="rise p-6" style="animation-delay: {320 + i * 80}ms">
        <div
          class="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10 text-primary"
        >
          <Icon class="h-5 w-5" />
        </div>
        <h2 class="mt-4 text-base font-semibold text-card-foreground">
          {title}
        </h2>
        <p class="mt-2 text-sm text-muted-foreground">{text}</p>
      </Card>
    {/each}
  </section>

  <footer
    class="rise mt-16 text-center text-sm text-muted-foreground [animation-delay:560ms]"
  >
    Учебный проект: FastAPI, PostgreSQL, Svelte 5
    <span class="mx-1">·</span>
    <a
      href="https://github.com/lenyadev/spendlog"
      class="underline underline-offset-2 hover:text-foreground"
      target="_blank"
      rel="noopener noreferrer"
    >
      репозиторий
    </a>
  </footer>
</main>
