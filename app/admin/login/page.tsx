'use client';
// 管理者のログイン(メール + パスワード。管理者のユーザーは Supabase の Authentication で作る)
import { useState } from 'react';
import { supabaseBrowser } from '@/lib/supabase/client';

export default function AdminLogin() {
  const [email, setEmail] = useState('');
  const [pw, setPw] = useState('');
  const [err, setErr] = useState('');
  const [busy, setBusy] = useState(false);
  const submit = async (e: React.FormEvent) => {
    e.preventDefault(); setBusy(true); setErr('');
    const { error } = await supabaseBrowser().auth.signInWithPassword({ email, password: pw });
    setBusy(false);
    if (error) { setErr('メールアドレスかパスワードが違います'); return; }
    location.href = '/admin';
  };
  return (
    <div className="min-h-screen bg-ink-950 flex items-center justify-center p-5">
      <form onSubmit={submit} className="w-full max-w-sm rounded-2xl bg-ink-900 border border-white/10 p-6 space-y-3">
        <h1 className="text-lg font-bold">操作ガイド 管理</h1>
        <input value={email} onChange={(e) => setEmail(e.target.value)} placeholder="メールアドレス" className="w-full rounded-xl bg-ink-800 px-3 py-2.5 outline-none ring-1 ring-white/10 focus:ring-gold-400" />
        <input type="password" value={pw} onChange={(e) => setPw(e.target.value)} placeholder="パスワード" className="w-full rounded-xl bg-ink-800 px-3 py-2.5 outline-none ring-1 ring-white/10 focus:ring-gold-400" />
        {err && <p className="text-sm text-red-300">{err}</p>}
        <button disabled={busy} className="w-full rounded-xl bg-gold-400 text-ink-950 font-bold py-2.5 disabled:opacity-50">{busy ? '確認中...' : 'ログイン'}</button>
      </form>
    </div>
  );
}
