import { describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/svelte';
import userEvent from '@testing-library/user-event';
import TransactionForm from './TransactionForm.svelte';
import { ValidationError } from '$lib/api/errors';

const categories = [
  { id: 1, name: 'Еда' },
  { id: 2, name: 'Транспорт' },
];

function setup(onsubmit = vi.fn().mockResolvedValue(undefined)) {
  const user = userEvent.setup();
  render(TransactionForm, { props: { categories, onsubmit } });
  return { user, onsubmit };
}

describe('TransactionForm', () => {
  it('shows errors and does not submit empty fields', async () => {
    const { user, onsubmit } = setup();

    await user.click(screen.getByRole('button', { name: 'Сохранить' }));

    expect(screen.getByText(/Введите сумму/)).toBeInTheDocument();
    expect(screen.getByText('Выберите категорию')).toBeInTheDocument();
    expect(onsubmit).not.toHaveBeenCalled();
  });

  it('rejects an invalid amount', async () => {
    const { user, onsubmit } = setup();

    await user.type(screen.getByLabelText('Сумма'), 'abc');
    await user.selectOptions(screen.getByLabelText('Категория'), '1');
    await user.click(screen.getByRole('button', { name: 'Сохранить' }));

    expect(screen.getByText(/Введите сумму/)).toBeInTheDocument();
    expect(onsubmit).not.toHaveBeenCalled();
  });

  it('submits the amount as a normalized string, not a number', async () => {
    const { user, onsubmit } = setup();

    await user.type(screen.getByLabelText('Сумма'), '150,5');
    await user.selectOptions(screen.getByLabelText('Категория'), '1');
    await user.type(screen.getByLabelText('Комментарий'), 'Кофе');
    await user.click(screen.getByRole('button', { name: 'Сохранить' }));

    expect(onsubmit).toHaveBeenCalledWith(
      expect.objectContaining({
        type: 'expense',
        amount: '150.5',
        category_id: 1,
        comment: 'Кофе',
        date: expect.stringMatching(/Z$/),
      }),
    );
  });

  it('sends income when the type is switched', async () => {
    const { user, onsubmit } = setup();

    await user.click(screen.getByRole('button', { name: 'Доход' }));
    await user.type(screen.getByLabelText('Сумма'), '70000');
    await user.selectOptions(screen.getByLabelText('Категория'), '2');
    await user.click(screen.getByRole('button', { name: 'Сохранить' }));

    expect(onsubmit).toHaveBeenCalledWith(
      expect.objectContaining({
        type: 'income',
        amount: '70000',
        comment: null,
      }),
    );
  });

  it('shows server validation errors under the field', async () => {
    const onsubmit = vi
      .fn()
      .mockRejectedValue(
        new ValidationError({ amount: 'Должно быть больше 0' }),
      );
    const { user } = setup(onsubmit);

    await user.type(screen.getByLabelText('Сумма'), '0');
    await user.selectOptions(screen.getByLabelText('Категория'), '1');
    await user.click(screen.getByRole('button', { name: 'Сохранить' }));

    expect(await screen.findByText('Должно быть больше 0')).toBeInTheDocument();
  });

  it('asks to create a category first when there are none', () => {
    render(TransactionForm, { props: { categories: [], onsubmit: vi.fn() } });

    expect(screen.getByText(/Сначала создайте категорию/)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Сохранить' })).toBeDisabled();
  });
});
