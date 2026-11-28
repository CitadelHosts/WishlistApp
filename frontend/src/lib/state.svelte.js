import { api, getToken, setToken, setUnauthorizedHandler } from './api.js';

// --- routing (hash based so links work behind any static host) -------------

function currentPath() {
  return location.hash.replace(/^#/, '') || '/';
}

export const route = $state({ path: currentPath() });

window.addEventListener('hashchange', () => {
  route.path = currentPath();
  window.scrollTo(0, 0);
});

export function go(path) {
  location.hash = path;
}

// --- session ---------------------------------------------------------------

export const session = $state({
  loaded: false,
  needsSetup: false,
  user: null,
  groups: [],
});

export function applyAuth(data) {
  if (data.token) setToken(data.token);
  session.user = data.user;
  session.groups = data.groups;
}

export function clearAuth() {
  setToken(null);
  session.user = null;
  session.groups = [];
}

setUnauthorizedHandler(() => {
  clearAuth();
});

export async function refreshMe() {
  const data = await api('/me');
  applyAuth(data);
}

export async function boot() {
  try {
    const status = await api('/setup/status');
    session.needsSetup = status.needs_setup;
    if (getToken()) {
      try {
        await refreshMe();
      } catch {
        clearAuth();
      }
    }
  } finally {
    session.loaded = true;
  }
}

export async function logout() {
  try {
    await api('/auth/logout', { method: 'POST' });
  } catch {
    /* ignore */
  }
  clearAuth();
  go('/');
}

// --- toasts ------------------------------------------------------------------

export const toasts = $state({ list: [] });
let toastId = 0;

export function toast(message, kind = 'ok') {
  const id = ++toastId;
  toasts.list = [...toasts.list.slice(-1), { id, message, kind }];
  setTimeout(() => {
    toasts.list = toasts.list.filter((t) => t.id !== id);
  }, 3200);
}

export function inviteLink(code) {
  return `${location.origin}${location.pathname}#/join/${code}`;
}
