// サーバー側(Server Component / Route Handler)の Supabase。ログインの cookie を読み書きする
import { createServerClient } from '@supabase/ssr';
import { createClient } from '@supabase/supabase-js';
import { cookies } from 'next/headers';

// Next.js 14 は、サーバーの fetch(GET)の結果を勝手に保存して使い回す(Data Cache)。supabase-js の読み出しも GET なので、
// 保存されると「さっき登録した行が見つからない」「権限を変えたのに古いまま」になる(2026-12-24 に /sso で実際に起きた)。
// Supabase への通信は毎回取りに行かせる
const noStoreFetch: typeof fetch = (input, init) => fetch(input, { ...init, cache: 'no-store' });

export function supabaseServer() {
  const store = cookies();
  return createServerClient(process.env.NEXT_PUBLIC_SUPABASE_URL!, process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!, {
    global: { fetch: noStoreFetch },
    cookies: {
      getAll: () => store.getAll(),
      setAll: (list: { name: string; value: string; options?: any }[]) => {
        try { list.forEach(({ name, value, options }) => store.set(name, value, options)); } catch { /* Server Component からは書けない(middleware が更新する) */ }
      },
    },
  });
}

// service role(管理の API だけで使う。ブラウザには出さない)
export function supabaseAdmin() {
  return createClient(process.env.NEXT_PUBLIC_SUPABASE_URL!, process.env.SUPABASE_SERVICE_ROLE_KEY!, {
    auth: { persistSession: false, autoRefreshToken: false },
    global: { fetch: noStoreFetch },
  });
}
