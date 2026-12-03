// Supabase RPC access (PostgREST). All data goes through security-definer functions.
export const SB_URL = 'https://mmawkcxdaprlbnebajte.supabase.co';
export const SB_KEY = 'sb_publishable_aj8bvotHB80CTDcAqJsuZw_RlRyDM3Y';

export class ApiError extends Error {}

export async function rpc(fn, args = {}, { timeout = 20000 } = {}) {
  const ctl = new AbortController();
  const t = setTimeout(() => ctl.abort(), timeout);
  try {
    const r = await fetch(`${SB_URL}/rest/v1/rpc/${fn}`, {
      method: 'POST',
      headers: { apikey: SB_KEY, 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify(args),
      signal: ctl.signal,
    });
    const txt = await r.text();
    let data = null;
    try { data = txt ? JSON.parse(txt) : null; } catch { data = txt; }
    if (!r.ok) throw new ApiError((data && data.message) || ('HTTP ' + r.status));
    return data;
  } finally {
    clearTimeout(t);
  }
}
