import { expect, test } from '@playwright/test';

const password = 'Passw0rd-e2e';

test('full flow: register, category, transaction, limit, report', async ({
  page,
}) => {
  // уникальный email: повторный запуск не упирается в 409
  const email = `e2e-${Date.now()}@example.com`;

  await test.step('register', async () => {
    await page.goto('/register');
    await page.getByLabel('Email').fill(email);
    await page.getByLabel('Пароль').fill(password);
    await page.getByRole('button', { name: 'Зарегистрироваться' }).click();
    await expect(page).toHaveURL(/\/login$/);
  });

  await test.step('login and keep session after reload', async () => {
    await page.getByLabel('Email').fill(email);
    await page.getByLabel('Пароль').fill(password);
    await page.getByRole('button', { name: 'Войти' }).click();
    await expect(page.getByRole('link', { name: 'Операции' })).toBeVisible();

    await page.reload();
    await expect(page.getByRole('link', { name: 'Операции' })).toBeVisible();
  });

  await test.step('create a category', async () => {
    await page.getByRole('link', { name: 'Категории' }).click();
    await page.getByLabel('Название новой категории').fill('Продукты');
    await page.getByRole('button', { name: 'Добавить' }).click();
    await expect(page.getByText('Продукты')).toBeVisible();
  });

  await test.step('create a transaction', async () => {
    await page.getByRole('link', { name: 'Операции' }).click();
    await page.getByRole('button', { name: 'Добавить' }).click();

    const form = page.locator('form');
    await form.getByLabel('Сумма').fill('1200,50');
    await form.getByLabel('Категория').selectOption({ label: 'Продукты' });
    await form.getByLabel('Комментарий').fill('Ужин');
    await form.getByRole('button', { name: 'Добавить' }).click();

    const row = page.getByRole('row', { name: /Ужин/ });
    await expect(row).toContainText(/−1\s200,50/);
  });

  await test.step('set the limit', async () => {
    await page.getByRole('link', { name: 'Лимит', exact: true }).click();
    await page.getByLabel('Сумма лимита на месяц').fill('5000');
    await page.getByRole('button', { name: 'Установить' }).click();

    await expect(page.getByText('Лимит сохранён')).toBeVisible();
    await expect(page.getByText('Потрачено').locator('..')).toContainText(
      /1\s200,50/,
    );
    await expect(
      page.getByText(/Вы в рамках бюджета, осталось 3\s799,50/),
    ).toBeVisible();
  });

  await test.step('check the report', async () => {
    await page.getByRole('link', { name: 'Отчёты' }).click();
    await expect(page.getByRole('row', { name: /Продукты/ })).toContainText(
      /1\s200,50/,
    );
    await expect(page.getByRole('row', { name: /Итого/ })).toContainText(
      /1\s200,50/,
    );
  });

  await test.step('log out', async () => {
    await page.getByRole('button', { name: 'Выйти' }).click();
    await expect(page).toHaveURL(/\/login$/);
    const token = await page.evaluate(() =>
      localStorage.getItem('spendlog_access_token'),
    );
    expect(token).toBeNull();
  });
});

test('guest is redirected to login from private pages', async ({ page }) => {
  for (const path of [
    '/',
    '/transactions',
    '/categories',
    '/limit',
    '/reports',
  ]) {
    await page.goto(path);
    await expect(page).toHaveURL(/\/login$/);
  }
});
