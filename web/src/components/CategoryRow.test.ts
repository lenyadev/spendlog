import { describe, expect, it, vi } from 'vitest';
import { render, screen, waitFor, within } from '@testing-library/svelte';
import userEvent from '@testing-library/user-event';
import CategoryRow from './CategoryRow.svelte';
import { ApiError } from '$lib/api/errors';

const category = { id: 1, name: 'Еда' };

function setup(
  handlers: {
    onrename?: () => Promise<void>;
    ondelete?: () => Promise<void>;
  } = {},
) {
  const user = userEvent.setup();
  const onrename = vi.fn(handlers.onrename ?? (() => Promise.resolve()));
  const ondelete = vi.fn(handlers.ondelete ?? (() => Promise.resolve()));
  render(CategoryRow, { props: { category, onrename, ondelete } });
  return { user, onrename, ondelete };
}

describe('CategoryRow', () => {
  it('requires confirmation before deleting', async () => {
    const { user, ondelete } = setup();

    await user.click(screen.getByRole('button', { name: 'Удалить' }));
    const dialog = await screen.findByRole('alertdialog');
    expect(ondelete).not.toHaveBeenCalled();

    await user.click(within(dialog).getByRole('button', { name: 'Удалить' }));
    expect(ondelete).toHaveBeenCalledOnce();
  });

  it('cancels deletion', async () => {
    const { user, ondelete } = setup();

    await user.click(screen.getByRole('button', { name: 'Удалить' }));
    const dialog = await screen.findByRole('alertdialog');
    await user.click(within(dialog).getByRole('button', { name: 'Отмена' }));

    expect(ondelete).not.toHaveBeenCalled();
    await waitFor(() =>
      expect(screen.queryByRole('alertdialog')).not.toBeInTheDocument(),
    );
  });

  it('explains why a category with transactions cannot be deleted', async () => {
    const { user } = setup({
      ondelete: () => Promise.reject(new ApiError(409, 'conflict')),
    });

    await user.click(screen.getByRole('button', { name: 'Удалить' }));
    const dialog = await screen.findByRole('alertdialog');
    await user.click(within(dialog).getByRole('button', { name: 'Удалить' }));

    expect(
      await within(dialog).findByText(/Нельзя удалить/),
    ).toBeInTheDocument();
  });

  it('renames with the typed value', async () => {
    const { user, onrename } = setup();

    await user.click(screen.getByRole('button', { name: 'Переименовать' }));
    const input = screen.getByLabelText('Название категории');
    await user.clear(input);
    await user.type(input, 'Продукты');
    await user.click(screen.getByRole('button', { name: 'Сохранить' }));

    expect(onrename).toHaveBeenCalledWith('Продукты');
  });

  it('shows a message for a duplicate name', async () => {
    const { user } = setup({
      onrename: () => Promise.reject(new ApiError(409, 'conflict')),
    });

    await user.click(screen.getByRole('button', { name: 'Переименовать' }));
    await user.click(screen.getByRole('button', { name: 'Сохранить' }));

    expect(
      await screen.findByText('Категория с таким названием уже есть'),
    ).toBeInTheDocument();
  });

  it('leaves edit mode on Escape', async () => {
    const { user } = setup();

    await user.click(screen.getByRole('button', { name: 'Переименовать' }));
    await user.click(screen.getByLabelText('Название категории'));
    await user.keyboard('{Escape}');

    expect(
      screen.queryByLabelText('Название категории'),
    ).not.toBeInTheDocument();
  });
});
