// /api/* を横取りして window.__FAKE_API__[path](body, url, init) に渡す
const orig = window.fetch.bind(window);
window.fetch = async (url, init = {}) => {
  const u = new URL(String(url), location.href);
  if (u.origin === location.origin && u.pathname.startsWith('/api/')) {
    let body = null; try { body = init.body ? JSON.parse(init.body) : null; } catch { body = init.body; }
    (window.__FAKE_LOG__ = window.__FAKE_LOG__ || []).push(['fetch', u.pathname + u.search, body]);
    const h = (window.__FAKE_API__ || {})[u.pathname];
    await new Promise((r) => setTimeout(r, 30));
    const out = h ? await h(body, u, init) : (window.__FAKE_API_DEFAULT__ ? window.__FAKE_API_DEFAULT__(body, u) : { status: 200, json: { ok: true } });
    const st = out.status || 200;
    if (out.blob) return new Response(out.blob, { status: st });
    return new Response(JSON.stringify(out.json ?? {}), { status: st, headers: { 'Content-Type': 'application/json' } });
  }
  return orig(url, init);
};
