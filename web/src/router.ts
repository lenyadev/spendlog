import { createRouter } from 'sv-router';
import { get } from 'svelte/store';
import { accessToken } from '$lib/stores/auth';
import Login from './routes/Login.svelte';
import Register from './routes/Register.svelte';
import Categories from './routes/Categories.svelte';
import Transactions from './routes/Transactions.svelte';
import Limit from './routes/Limit.svelte';
import Report from './routes/Report.svelte';
import NotFound from './routes/NotFound.svelte';
import Root from './routes/Root.svelte';

function requireAuth() {
  if (!get(accessToken)) {
    throw navigate('/login');
  }
}

function requireGuest() {
  if (get(accessToken)) {
    throw navigate('/');
  }
}

const authOnly = { beforeLoad: requireAuth };
const guestOnly = { beforeLoad: requireGuest };

export const { p, navigate, isActive, route } = createRouter({
  '/': {
    '/': Root,
  },
  '/login': {
    '/': Login,
    hooks: guestOnly,
  },
  '/register': {
    '/': Register,
    hooks: guestOnly,
  },
  '/categories': {
    '/': Categories,
    hooks: authOnly,
  },
  '/transactions': {
    '/': Transactions,
    hooks: authOnly,
  },
  '/limit': {
    '/': Limit,
    hooks: authOnly,
  },
  '/reports': {
    '/': Report,
    hooks: authOnly,
  },
  '*': NotFound,
});
