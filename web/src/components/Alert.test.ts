import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/svelte';
import Alert from './Alert.svelte';

describe('Alert', () => {
  it('renders nothing for an empty message', () => {
    render(Alert, { props: { message: '' } });
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
  });

  it('shows the message with alert role', () => {
    render(Alert, { props: { message: 'Что-то пошло не так' } });
    expect(screen.getByRole('alert')).toHaveTextContent('Что-то пошло не так');
  });
});
