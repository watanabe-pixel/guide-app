'use client';
// 章の一覧と逆引き検索(章のタイトルと関連ワードの部分一致。本人の権限のあるコースだけ)
import { useMemo, useState } from 'react';
import Link from 'next/link';
import type { CourseMeta, ChapterSummary } from '@/lib/courses';

type Group = { course: CourseMeta; chapters: ChapterSummary[] };

const norm = (s: string) => String(s || '').replace(/[！-～]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0xfee0))
  .replace(/[ァ-ン]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0x60)).toLowerCase().replace(/\s+/g, '');

export default function Home({ name, admin, groups, initialCourse }: { name: string; admin: boolean; groups: Group[]; initialCourse: string }) {
  const [q, setQ] = useState('');
  const [open, setOpen] = useState(initialCourse || groups.find((g) => g.chapters.length)?.course.id || '');
  const hits = useMemo(() => {
    const k = norm(q);
    if (!k) return [];
    const out: { g: Group; ch: ChapterSummary; by: string }[] = [];
    for (const g of groups) for (const ch of g.chapters) {
      if (norm(ch.title).includes(k)) out.push({ g, ch, by: '' });
      else { const kw = ch.keywords.find((w) => norm(w).includes(k) || k.includes(norm(w))); if (kw) out.push({ g, ch, by: kw }); }
    }
    return out;
  }, [q, groups]);

  return (
    <div className="min-h-screen bg-ink-950">
      <header className="bg-ink-900 border-b border-white/10">
        <div className="max-w-2xl mx-auto px-4 py-4 flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gold-400 text-ink-950 flex items-center justify-center font-black">G</div>
          <div className="flex-1">
            <p className="text-[11px] text-gold-400 font-bold tracking-widest">株式会社オンサイト</p>
            <h1 className="text-lg font-bold">勤怠・経費アプリ 操作ガイド</h1>
          </div>
          {admin && <Link href="/admin" className="text-xs bg-white/10 rounded-lg px-3 py-1.5">管理</Link>}
        </div>
      </header>

      <main className="max-w-2xl mx-auto px-4 py-4">
        {name && <p className="text-sm text-gray-200 mb-3">{name} さん、操作を体験して覚えましょう。</p>}

        {/* 逆引き検索 */}
        <div className="relative">
          <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="🔍 やりたいことで探す(例: 有給、振替、承認)"
            className="w-full rounded-2xl bg-white text-gray-900 px-4 py-3.5 text-[15px] outline-none ring-2 ring-transparent focus:ring-gold-400 placeholder:text-gray-400" />
          {q && <button type="button" onClick={() => setQ('')} className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 text-sm px-2">✕</button>}
        </div>

        {q ? (
          <section className="mt-4">
            <p className="text-xs text-gray-300 mb-2">「{q}」の検索結果 {hits.length}件</p>
            {hits.length === 0 && <p className="text-sm text-gray-300 bg-white/5 rounded-xl p-4">見つかりませんでした。別の言葉で探してみてください。</p>}
            <ul className="space-y-2">
              {hits.map(({ g, ch, by }) => (
                <li key={g.course.id + ch.id}>
                  <Link href={`/play/${g.course.id}/${ch.id}`} className="block rounded-2xl bg-ink-800 border border-white/10 px-4 py-3 active:bg-ink-700">
                    <p className="text-[11px] text-gold-400 font-bold">{g.course.app}アプリ {g.course.title}　第{ch.no}章</p>
                    <p className="font-bold mt-0.5">{ch.title}</p>
                    {by && <p className="text-[11px] text-gray-300 mt-0.5">関連: {by}</p>}
                  </Link>
                </li>
              ))}
            </ul>
          </section>
        ) : (
          <section className="mt-5 space-y-3">
            {groups.length === 0 && <p className="text-sm text-gray-300 bg-white/5 rounded-xl p-4">見られるガイドがありません。担当者にお問い合わせください。</p>}
            {groups.map((g) => (
              <div key={g.course.id} className="rounded-2xl bg-ink-900 border border-white/10 overflow-hidden">
                <button type="button" onClick={() => setOpen(open === g.course.id ? '' : g.course.id)} className="w-full flex items-center gap-3 px-4 py-3.5 text-left">
                  <span className={`text-[11px] font-bold px-2 py-0.5 rounded-full ${g.course.app === '勤怠' ? 'bg-sky-500/20 text-white' : 'bg-violet-500/25 text-white'}`}>{g.course.app}</span>
                  <span className="flex-1 font-bold">{g.course.title}{g.course.device === 'pc' && <span className="ml-2 text-[11px] text-gold-400">PC画面</span>}</span>
                  <span className="text-xs text-gray-300">{g.chapters.length ? `${g.chapters.length}章` : '準備中'}</span>
                  <span className="text-gray-300">{open === g.course.id ? '▲' : '▼'}</span>
                </button>
                {open === g.course.id && g.chapters.length > 0 && (
                  <ol className="border-t border-white/10">
                    {g.chapters.map((ch) => (
                      <li key={ch.id}>
                        <Link href={`/play/${g.course.id}/${ch.id}`} className="flex items-center gap-3 px-4 py-3 border-b border-white/5 active:bg-white/5">
                          <span className="w-12 shrink-0 text-xs text-gold-400 font-bold">第{ch.no}章</span>
                          <span className="flex-1 text-sm">{ch.title}</span>
                          <span className="text-gray-400">›</span>
                        </Link>
                      </li>
                    ))}
                  </ol>
                )}
              </div>
            ))}
          </section>
        )}
      </main>
    </div>
  );
}
