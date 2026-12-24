'use client';
// 勤怠アプリの「操作ガイド」ボタンから来たときの画面(/sso?t=<合図>)。2026-12-24
//   読み込み中の画面を出してから、合図を /api/sso に送ってログインし、返ってきた場所(一覧かログイン画面)へ移る
//   合図はアドレス欄から消す(戻る・再読み込みで使用済みの合図を送らないため)
import { useEffect, useRef, useState } from 'react';

export default function SsoPage() {
  const started = useRef(false);
  const [slow, setSlow] = useState(false);
  useEffect(() => {
    if (started.current) return; // 開発時の2回実行よけ
    started.current = true;
    const t = new URLSearchParams(window.location.search).get('t') || '';
    window.history.replaceState(null, '', '/sso');
    const slowTimer = setTimeout(() => setSlow(true), 8000);
    const ctrl = new AbortController();
    const stop = setTimeout(() => ctrl.abort(), 45000);
    fetch('/api/sso', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ t }), signal: ctrl.signal, cache: 'no-store' })
      .then((r) => r.json())
      .then((j) => window.location.replace(typeof j?.to === 'string' && j.to.startsWith('/') ? j.to : '/login?e=sso'))
      .catch(() => window.location.replace('/login?e=sso'))
      .finally(() => { clearTimeout(slowTimer); clearTimeout(stop); });
  }, []);
  return (
    <div className="min-h-screen bg-ink-950 flex items-center justify-center p-5">
      <div className="text-center">
        <div className="mx-auto w-12 h-12 rounded-full border-4 border-white/15 border-t-gold-400 animate-spin" />
        <p className="mt-5 font-bold text-white">操作ガイドを開いています</p>
        <p className="mt-2 text-sm text-gray-300">そのまま少しお待ちください</p>
        {slow && <p className="mt-4 text-sm text-gold-400">時間がかかっています。画面は閉じずにお待ちください</p>}
      </div>
    </div>
  );
}
