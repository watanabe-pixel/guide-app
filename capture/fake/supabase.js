// 撮影用の偽 Supabase クライアント(ブラウザ内のメモリDB)
// window.__FAKE_DB__ = { tables: { name: [rows] }, users: [{ id, email }] } を読む
const db = () => (window.__FAKE_DB__ = window.__FAKE_DB__ || { tables: {}, users: [] });
const table = (name) => (db().tables[name] = db().tables[name] || []);
const log = (...a) => { (window.__FAKE_LOG__ = window.__FAKE_LOG__ || []).push(a); };

let uid = 1000 + Math.floor(Math.random() * 1e8);
const newId = () => `00000000-0000-4000-8000-${String(++uid).padStart(12, '0')}`;

function pick(row, cols) {
  if (!cols || cols.trim() === '*' || cols.includes('(')) return { ...row };
  const out = {};
  cols.split(',').map((c) => c.trim()).filter(Boolean).forEach((c) => { const k = c.split(':').pop().trim(); out[k] = row[k] === undefined ? null : row[k]; });
  return out;
}
const cmp = (a, b) => (a === b ? 0 : a === null || a === undefined ? -1 : b === null || b === undefined ? 1 : a < b ? -1 : 1);

class Query {
  constructor(name) { this.name = name; this.filters = []; this.op = 'select'; this.cols = '*'; this.orders = []; this.lim = null; this.mode = 'many'; this.payload = null; this.opts = {}; this.ret = false; this.countOpt = null; this.rangeArg = null; }
  select(cols = '*', opts = {}) { if (this.op === 'select') this.cols = cols; else this.ret = true; this.retCols = cols; if (opts.count) this.countOpt = opts.count; if (opts.head) this.head = true; return this; }
  insert(p, o = {}) { this.op = 'insert'; this.payload = p; this.opts = o; return this; }
  upsert(p, o = {}) { this.op = 'upsert'; this.payload = p; this.opts = o; return this; }
  update(p) { this.op = 'update'; this.payload = p; return this; }
  delete() { this.op = 'delete'; return this; }
  _f(fn) { this.filters.push(fn); return this; }
  eq(c, v) { return this._f((r) => r[c] === v || (r[c] != null && v != null && String(r[c]) === String(v))); }
  neq(c, v) { return this._f((r) => r[c] !== v); }
  gt(c, v) { return this._f((r) => r[c] != null && r[c] > v); }
  gte(c, v) { return this._f((r) => r[c] != null && r[c] >= v); }
  lt(c, v) { return this._f((r) => r[c] != null && r[c] < v); }
  lte(c, v) { return this._f((r) => r[c] != null && r[c] <= v); }
  in(c, vs) { return this._f((r) => vs.map(String).includes(String(r[c]))); }
  is(c, v) { return this._f((r) => (v === null ? r[c] === null || r[c] === undefined : r[c] === v)); }
  not(c, op, v) { if (op === 'is') return this._f((r) => !(v === null ? r[c] == null : r[c] === v)); if (op === 'in') { const vs = String(v).replace(/[()]/g, '').split(',').map((s) => s.trim().replace(/^"|"$/g, '')); return this._f((r) => !vs.includes(String(r[c]))); } return this._f((r) => r[c] !== v); }
  ilike(c, p) { const re = new RegExp('^' + String(p).replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/%/g, '.*') + '$', 'i'); return this._f((r) => re.test(String(r[c] ?? ''))); }
  like(c, p) { return this.ilike(c, p); }
  or(expr) {
    const parts = String(expr).split(',').map((s) => s.trim());
    const fns = parts.map((p) => { const [c, op, ...rest] = p.split('.'); const v = rest.join('.'); if (op === 'eq') return (r) => String(r[c]) === v; if (op === 'is') return (r) => (v === 'null' ? r[c] == null : String(r[c]) === v); if (op === 'neq') return (r) => String(r[c]) !== v; if (op === 'ilike') return (r) => new RegExp(v.replace(/%/g, '.*').replace(/\*/g, '.*'), 'i').test(String(r[c] ?? '')); if (op === 'gte') return (r) => r[c] >= v; if (op === 'lte') return (r) => r[c] <= v; if (op === 'in') { const vs = v.replace(/[()]/g, '').split(','); return (r) => vs.includes(String(r[c])); } return () => true; });
    return this._f((r) => fns.some((f) => f(r)));
  }
  match(obj) { Object.entries(obj).forEach(([k, v]) => this.eq(k, v)); return this; }
  filter(c, op, v) { return this[op] ? this[op](c, v) : this; }
  contains(c, v) { return this._f((r) => Array.isArray(r[c]) && [].concat(v).every((x) => r[c].includes(x))); }
  order(c, o = {}) { this.orders.push([c, o.ascending !== false]); return this; }
  limit(n) { this.lim = n; return this; }
  range(a, b) { this.rangeArg = [a, b]; return this; }
  single() { this.mode = 'single'; return this; }
  maybeSingle() { this.mode = 'maybe'; return this; }
  abortSignal() { return this; }
  returns() { return this; }
  _run() {
    const rows = table(this.name);
    const match = (r) => this.filters.every((f) => f(r));
    let data = null; let error = null;
    if (this.op === 'select') {
      let out = rows.filter(match);
      for (const [c, asc] of [...this.orders].reverse()) out = [...out].sort((a, b) => (asc ? 1 : -1) * cmp(a[c], b[c]));
      if (this.rangeArg) out = out.slice(this.rangeArg[0], this.rangeArg[1] + 1);
      if (this.lim != null) out = out.slice(0, this.lim);
      const count = out.length;
      data = out.map((r) => pick(r, this.cols));
      if (this.head) data = null;
      log('select', this.name, count);
      return this._shape(data, error, count);
    }
    if (this.op === 'insert' || this.op === 'upsert') {
      const list = [].concat(this.payload).map((r) => ({ ...r }));
      const keys = this.op === 'upsert' ? String(this.opts.onConflict || 'id').split(',').map((s) => s.trim()) : null;
      const outRows = [];
      for (const r of list) {
        let ex = null;
        if (keys) ex = rows.find((x) => keys.every((k) => r[k] !== undefined && String(x[k]) === String(r[k])));
        if (ex) { Object.assign(ex, r, { updated_at: new Date().toISOString() }); outRows.push(ex); }
        else { const nr = { id: r.id || newId(), created_at: new Date().toISOString(), updated_at: new Date().toISOString(), ...r }; rows.push(nr); outRows.push(nr); }
      }
      log(this.op, this.name, outRows);
      data = this.ret ? outRows.map((r) => pick(r, this.retCols)) : null;
      return this._shape(data, null, outRows.length);
    }
    if (this.op === 'update') {
      const hit = rows.filter(match);
      hit.forEach((r) => Object.assign(r, this.payload, { updated_at: new Date().toISOString() }));
      log('update', this.name, hit, this.payload);
      data = this.ret ? hit.map((r) => pick(r, this.retCols)) : null;
      return this._shape(data, null, hit.length);
    }
    if (this.op === 'delete') {
      const keep = rows.filter((r) => !match(r));
      const removed = rows.filter(match);
      db().tables[this.name] = keep;
      log('delete', this.name, removed);
      data = this.ret ? removed : null;
      return this._shape(data, null, removed.length);
    }
    return { data: null, error: null };
  }
  _shape(data, error, count) {
    if (this.mode === 'single') { if (!data || data.length !== 1) return { data: null, error: { message: 'single row not found', code: 'PGRST116' }, count }; return { data: data[0], error, count }; }
    if (this.mode === 'maybe') return { data: data && data.length ? data[0] : null, error, count };
    return { data, error, count: this.countOpt ? count : null, status: 200 };
  }
  then(res, rej) { return new Promise((r) => setTimeout(r, 5)).then(() => this._run()).then(res, rej); }
}

const listeners = [];
let session = null;
try { const s = sessionStorage.getItem('__fake_session'); if (s) session = JSON.parse(s); } catch {}
const saveSession = () => { try { session ? sessionStorage.setItem('__fake_session', JSON.stringify(session)) : sessionStorage.removeItem('__fake_session'); } catch {} };
const makeSession = (user) => ({ access_token: 'fake-access-' + user.id, refresh_token: 'fake-refresh-' + user.id, user, expires_at: 9999999999 });

export function createClient() {
  return {
    from: (name) => new Query(name),
    rpc: async (fn, args) => { log('rpc', fn, args); const h = window.__FAKE_RPC__ && window.__FAKE_RPC__[fn]; return h ? h(args) : { data: null, error: null }; },
    channel: () => { const ch = { on: () => ch, subscribe: () => ch, unsubscribe: () => {} }; return ch; },
    removeChannel: () => {},
    storage: { from: () => ({ upload: async () => ({ data: { path: 'x' }, error: null }), createSignedUrl: async () => ({ data: { signedUrl: 'about:blank' }, error: null }), getPublicUrl: () => ({ data: { publicUrl: 'about:blank' } }), remove: async () => ({ data: null, error: null }), download: async () => ({ data: new Blob([]), error: null }) }) },
    functions: { invoke: async () => ({ data: null, error: null }) },
    auth: {
      getSession: async () => ({ data: { session }, error: null }),
      getUser: async () => ({ data: { user: session ? session.user : null }, error: null }),
      setSession: async ({ access_token }) => {
        const id = String(access_token || '').replace('fake-access-', '');
        const user = db().users.find((u) => u.id === id);
        if (!user) return { data: { session: null }, error: { message: 'invalid' } };
        session = makeSession(user); saveSession();
        listeners.forEach((l) => l('SIGNED_IN', session));
        return { data: { session, user }, error: null };
      },
      signInWithPassword: async ({ email, password }) => {
        const user = db().users.find((u) => String(u.email).toLowerCase() === String(email).toLowerCase() && u.password === password);
        if (!user) return { data: { session: null, user: null }, error: { message: 'Invalid login credentials' } };
        session = makeSession(user); saveSession();
        listeners.forEach((l) => l('SIGNED_IN', session));
        return { data: { session, user }, error: null };
      },
      signOut: async () => { session = null; saveSession(); listeners.forEach((l) => l('SIGNED_OUT', null)); return { error: null }; },
      onAuthStateChange: (cb) => { listeners.push(cb); return { data: { subscription: { unsubscribe: () => {} } } }; },
      updateUser: async () => ({ data: {}, error: null }),
      refreshSession: async () => ({ data: { session }, error: null }),
      resetPasswordForEmail: async () => ({ data: {}, error: null }),
    },
  };
}
export const fakeSession = { makeSession };
