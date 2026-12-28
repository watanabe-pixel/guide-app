'use client';
// 体験の画面。スクショの上に、本物の入力欄・ボタンと同じ位置に透明な操作部品を重ねて、正しい操作かを判定する。
//   入力(fill)・選択(select)は順不同。押す(click/check)は、それより前の操作がすべて正しく終わってから。
//   違う場所を押したら、正しい場所を光らせてポップアップで案内する(間違いの回数は数えない・記録しない)。
import { useEffect, useMemo, useRef, useState } from 'react';
import Link from 'next/link';
import type { Chapter, Target } from '@/lib/courses';

type Props = {
  courseId: string; courseTitle: string; chapter: Chapter; chapterNo: number; chapterCount: number;
  next: { id: string; title: string } | null; prev: { id: string; title: string } | null;
};

// 全角→半角・前後の空白を除く(メールは大文字小文字を区別しない)
const norm = (v: string) => String(v ?? '').replace(/[！-～]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0xfee0)).replace(/　/g, ' ').trim();
const same = (a: string, b: string) => norm(a).toLowerCase() === norm(b).toLowerCase();

const describe = (t: Target) => {
  const name = t.label ? `「${t.label}」` : 'ここ';
  if (t.type === 'fill') return `${name}に「${t.value}」と入力します`;
  if (t.type === 'select') return `${name}で「${t.value}」を選びます`;
  return `${name}を押します`;
};


// 色の文字列(rgb(…) / #rrggbb / #rgb)→ [r,g,b]。読めなければ null
function parseColor(c?: string): [number, number, number] | null {
  if (!c) return null;
  const m = /^rgba?\(\s*(\d+)[,\s]+(\d+)[,\s]+(\d+)/i.exec(c);
  if (m) return [+m[1], +m[2], +m[3]];
  const h = /^#([0-9a-f]{3}|[0-9a-f]{6})$/i.exec(c.trim());
  if (!h) return null;
  const x = h[1].length === 3 ? h[1].split('').map((d) => d + d).join('') : h[1];
  return [parseInt(x.slice(0, 2), 16), parseInt(x.slice(2, 4), 16), parseInt(x.slice(4, 6), 16)];
}
const luminance = ([r, g, b]: [number, number, number]) => {
  const f = (v: number) => { const s = v / 255; return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4); };
  return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
};
export const contrast = (a: [number, number, number], b: [number, number, number]) => {
  const [l1, l2] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (l1 + 0.05) / (l2 + 0.05);
};
// 背景の上で読める文字色。元の色の差が足りなければ、濃い紺(#1e293b)と白のうち差が大きいほう
export function readableColor(color: string | undefined, background: string): string {
  const bg = parseColor(background) || [30, 58, 138];
  const fg = parseColor(color);
  if (fg && contrast(fg, bg) >= 4.5) return color as string;
  const dark: [number, number, number] = [30, 41, 59];
  return contrast(dark, bg) >= contrast([255, 255, 255], bg) ? '#1e293b' : '#fff';
}

export default function Player({ courseId, courseTitle, chapter, chapterNo, chapterCount, next, prev }: Props) {
  const [pageIdx, setPageIdx] = useState(0);
  const [values, setValues] = useState<Record<number, string>>({});
  const [done, setDone] = useState<Record<number, boolean>>({});
  const [popup, setPopup] = useState<{ title: string; body: string; target: number } | null>(null);
  const [dialog, setDialog] = useState<{ type: string; message: string; afterTarget: number } | null>(null);
  const [flash, setFlash] = useState(false);
  // 光らせている操作部品(ポップアップを閉じても、その操作が終わるまで光らせておく)
  const [hint, setHint] = useState(-1);
  const [showIntro, setShowIntro] = useState(!!chapter.intro);
  const finished = pageIdx >= chapter.pages.length;
  const page = finished ? null : chapter.pages[pageIdx];
  const shot = finished ? chapter.final : page!;
  const imgSrc = `/api/img/${courseId}/${chapter.id}/${shot.image}`;

  // 画面の幅に合わせた縮尺
  const wrapRef = useRef<HTMLDivElement>(null);
  const [cw, setCw] = useState(0);
  useEffect(() => {
    const el = wrapRef.current; if (!el) return;
    const ro = new ResizeObserver(() => setCw(el.clientWidth));
    ro.observe(el); setCw(el.clientWidth);
    return () => ro.disconnect();
  }, []);
  const scale = cw ? cw / shot.width : 0;

  // ページが変わったら状態を戻す
  useEffect(() => { setValues({}); setDone({}); setPopup(null); setDialog(null); setHint(-1); window.scrollTo({ top: 0 }); }, [pageIdx]);
  useEffect(() => { if (popup && popup.target >= 0) setHint(popup.target); }, [popup]);
  useEffect(() => { if (hint >= 0 && done[hint]) setHint(-1); }, [done, hint]);

  // 次のページの画像を先に読んでおく
  useEffect(() => {
    const nx = pageIdx + 1 < chapter.pages.length ? chapter.pages[pageIdx + 1] : chapter.final;
    if (nx) { const im = new Image(); im.src = `/api/img/${courseId}/${chapter.id}/${nx.image}`; }
  }, [pageIdx, chapter, courseId]);

  const targets = page?.targets || [];
  const firstUndone = useMemo(() => targets.findIndex((_, i) => !done[i]), [targets, done]);

  const advance = () => {
    setFlash(true);
    setTimeout(() => { setFlash(false); setPageIdx((p) => p + 1); }, 650);
  };

  const markDone = (i: number) => {
    const nd = { ...done, [i]: true };
    setDone(nd);
    if (targets.every((_, k) => nd[k])) advance();
  };

  const guide = (i: number, title = 'そこではありません') => {
    if (i < 0) return;
    setPopup({ title, body: `${describe(targets[i])}。光っている場所を操作しましょう。`, target: i });
  };

  const onFill = (i: number, v: string) => {
    setValues((s) => ({ ...s, [i]: v }));
    const t = targets[i];
    if (same(v, t.value || '')) { if (!done[i]) markDone(i); }
    else if (done[i]) setDone((d) => ({ ...d, [i]: false }));
  };

  const onSelect = (i: number, v: string) => {
    const t = targets[i];
    const label = t.box.options?.find((o) => o.value === v)?.label ?? v;
    if (same(label, t.value || '') || same(v, t.value || '')) { setValues((s) => ({ ...s, [i]: v })); markDone(i); }
    else { setValues((s) => ({ ...s, [i]: '' })); setPopup({ title: 'ちがう項目です', body: `${describe(t)}。`, target: i }); }
  };

  const onClickTarget = (i: number) => {
    const before = targets.findIndex((_, k) => k < i && !done[k]);
    if (before >= 0) { setPopup({ title: '先にこちらを操作しましょう', body: `${describe(targets[before])}。`, target: before }); return; }
    if (firstUndone !== i) { guide(firstUndone); return; }
    const ds = targets[i].dialogs;
    if (ds && ds.length) { setDialog({ ...ds[0], afterTarget: i }); return; }
    markDone(i);
  };

  const onMiss = () => { if (!finished && firstUndone >= 0) guide(firstUndone); };

  const box = (t: Target) => ({ left: t.box.x * scale, top: t.box.y * scale, width: t.box.w * scale, height: t.box.h * scale });
  const fontPx = (t: Target) => Math.max(11, parseFloat(t.box.style?.fontSize || '16') * scale);
  // ★2026-12-28: 入力欄・選択欄の文字色。元アプリの文字色(box.style.color)を使う(前は白に固定していて、明るい欄で文字が見えなかった)
  //   元の色でも背景との差が小さい(コントラスト比 4.5 未満。例: 未選択の灰色)ときは、背景に合わせて濃い紺か白にする
  const inputColors = (t: Target) => {
    const bg = t.box.style?.background || '#1e3a8a';
    return { background: bg, color: readableColor(t.box.style?.color, bg) };
  };

  const isPc = chapter.device === 'pc';

  return (
    <div className="min-h-screen bg-ink-950 text-white">
      {/* 上の帯: 戻る・章の名前・進み具合 */}
      <header className="sticky top-0 z-30 bg-ink-900/95 backdrop-blur border-b border-white/10">
        <div className={`mx-auto ${isPc ? 'max-w-6xl' : 'max-w-md'} px-3 py-2 flex items-center gap-2`}>
          <Link href={`/?course=${courseId}`} className="text-sm text-gray-300 px-2 py-1 rounded-lg bg-white/5 shrink-0">‹ 一覧</Link>
          <div className="flex-1 min-w-0">
            <p className="text-[11px] text-gold-400 font-bold truncate">{courseTitle}</p>
            <p className="text-sm font-bold truncate">第{chapterNo}章　{chapter.title}</p>
          </div>
          <span className="text-xs text-gray-300 shrink-0">{finished ? 'クリア' : `${pageIdx + 1} / ${chapter.pages.length}`}</span>
        </div>
        <div className="h-1 bg-white/10"><div className="h-1 bg-gold-400 transition-all" style={{ width: `${(Math.min(pageIdx, chapter.pages.length) / chapter.pages.length) * 100}%` }} /></div>
      </header>

      <main className={`mx-auto ${isPc ? 'max-w-6xl' : 'max-w-md'} px-2 pb-10`}>
        {/* 問題文 */}
        {!finished && page && (
          <section className="my-3 rounded-2xl bg-ink-800 border border-white/10 p-3.5 shadow-lg">
            <p key={`${chapter.id}-${pageIdx}`} className="guide-hint-glow text-[15px] leading-relaxed font-bold border-l-4 border-gold-400 pl-2.5 rounded-r-lg py-1">{page.say}</p>
            {page.note && <p className="mt-2 text-xs leading-relaxed text-gray-200 bg-white/5 rounded-lg px-2.5 py-2">💡 {page.note}</p>}
          </section>
        )}
        {isPc && (
          <p className="md:hidden my-2 text-xs text-gold-400 bg-gold-400/10 rounded-lg px-3 py-2">このコースはPCの画面です。PCで開くと見やすくなります。</p>
        )}

        {/* アプリの画面(スクショ + 操作部品) */}
        <div ref={wrapRef} className="relative w-full rounded-xl overflow-hidden ring-1 ring-white/15 shadow-2xl select-none"
          style={{ height: scale ? shot.height * scale : undefined }}>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={imgSrc} alt="" draggable={false} className="absolute inset-0 w-full h-full" onClick={onMiss} />
          {!finished && scale > 0 && targets.map((t, i) => {
            const st = box(t);
            const hl = hint === i;
            const common = { position: 'absolute' as const, ...st };
            if (t.type === 'fill') {
              const inputType = t.box.tag === 'textarea' ? 'textarea' : ['password', 'time', 'date', 'email', 'number'].includes(t.box.type) ? t.box.type : 'text';
              const style = { ...common, fontSize: fontPx(t), ...inputColors(t),
                borderRadius: parseFloat(t.box.style?.radius || '6') * scale, paddingLeft: parseFloat(t.box.style?.paddingLeft || '8') * scale,
                fontWeight: t.box.style?.fontWeight as any };
              return (
                <div key={i}>
                  {inputType === 'textarea'
                    ? <textarea style={style} value={values[i] || ''} onChange={(e) => onFill(i, e.target.value)}
                        className={`outline-none border-2 ${done[i] ? 'border-emerald-400' : 'border-transparent'} p-1`} />
                    : <input type={inputType} style={style} value={values[i] || ''} onChange={(e) => onFill(i, e.target.value)}
                        autoComplete="off" autoCapitalize="none" spellCheck={false}
                        className={`outline-none border-2 ${done[i] ? 'border-emerald-400' : 'border-transparent'} focus:border-gold-400`} />}
                  {hl && <div className="pointer-events-none absolute rounded-lg border-[3px] border-gold-400 animate-ring" style={st} />}
                </div>
              );
            }
            if (t.type === 'select') {
              return (
                <div key={i}>
                  <select style={{ ...common, fontSize: fontPx(t), ...inputColors(t),
                    paddingLeft: parseFloat(t.box.style?.paddingLeft || '8') * scale, borderRadius: parseFloat(t.box.style?.radius || '6') * scale }}
                    value={values[i] ?? (t.box.options?.[0]?.value ?? '')} onChange={(e) => onSelect(i, e.target.value)}
                    className={`outline-none border-2 ${done[i] ? 'border-emerald-400' : 'border-transparent'}`}>
                    {(t.box.options || []).map((o) => <option key={o.value + o.label} value={o.value}>{o.label}</option>)}
                  </select>
                  {hl && <div className="pointer-events-none absolute rounded-lg border-[3px] border-gold-400 animate-ring" style={st} />}
                </div>
              );
            }
            return (
              <button key={i} type="button" aria-label={t.label || '操作'} onClick={() => onClickTarget(i)}
                style={common} className={`rounded-lg ${done[i] ? 'bg-emerald-400/25 ring-2 ring-emerald-400' : ''} ${hl ? 'border-[3px] border-gold-400 animate-ring' : ''}`} />
            );
          })}

          {/* 正解のしるし */}
          {flash && (
            <div className="absolute inset-0 flex items-center justify-center bg-black/30 pointer-events-none">
              <div className="animate-pop rounded-2xl bg-emerald-500 text-white font-bold text-lg px-6 py-3 shadow-2xl">◯ 正解！</div>
            </div>
          )}

          {/* アプリが出す確認(confirm / alert)の再現 */}
          {dialog && (
            <div className="absolute inset-0 bg-black/50 flex items-center justify-center p-4">
              <div className="animate-pop w-full max-w-xs rounded-2xl bg-white text-gray-900 shadow-2xl overflow-hidden">
                <p className="px-4 pt-4 pb-3 text-sm whitespace-pre-wrap leading-relaxed">{dialog.message}</p>
                <div className="flex border-t border-gray-200">
                  {dialog.type === 'confirm' && (
                    <button type="button" className="flex-1 py-3 text-sm text-gray-600 border-r border-gray-200"
                      onClick={() => setPopup({ title: 'ここでは「OK」を押しましょう', body: 'キャンセルすると、操作は取りやめになります。', target: -1 })}>キャンセル</button>
                  )}
                  <button type="button" className="flex-1 py-3 text-sm font-bold text-blue-700"
                    onClick={() => { const i = dialog.afterTarget; setDialog(null); markDone(i); }}>OK</button>
                </div>
              </div>
            </div>
          )}

          {/* クリアの画面 */}
          {finished && (
            <div className="absolute inset-x-0 bottom-0 p-3">
              <div className="animate-pop rounded-2xl bg-ink-900/95 border border-gold-400/60 p-4 shadow-2xl">
                <p className="text-gold-400 font-bold text-lg">🎉 第{chapterNo}章 クリア</p>
                <p className="mt-1 text-sm leading-relaxed text-gray-100">{chapter.final.say}</p>
                <div className="mt-3 grid gap-2">
                  {next && <Link href={`/play/${courseId}/${next.id}`} className="block text-center rounded-xl bg-gold-400 text-ink-950 font-bold py-3 px-3 truncate">次の章へ　{next.title} ›</Link>}
                  <div className="flex gap-2">
                    <button type="button" onClick={() => setPageIdx(0)} className="flex-1 rounded-xl bg-white/10 py-2.5 text-sm font-bold">もう一度</button>
                    <Link href={`/?course=${courseId}`} className="flex-1 text-center rounded-xl bg-white/10 py-2.5 text-sm font-bold">章の一覧へ</Link>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>

        <div className="mt-3 flex justify-between text-xs text-gray-300">
          {prev ? <Link href={`/play/${courseId}/${prev.id}`} className="px-2 py-1">‹ 前の章</Link> : <span />}
          <span>第{chapterNo}章 / 全{chapterCount}章</span>
          {next ? <Link href={`/play/${courseId}/${next.id}`} className="px-2 py-1">次の章 ›</Link> : <span />}
        </div>
      </main>

      {/* 章のはじめの説明 */}
      {showIntro && (
        <div className="fixed inset-0 z-40 bg-black/60 flex items-center justify-center p-5" onClick={() => setShowIntro(false)}>
          <div className="animate-pop w-full max-w-sm rounded-2xl bg-ink-800 border border-white/10 p-5 shadow-2xl">
            <p className="text-xs text-gold-400 font-bold">第{chapterNo}章</p>
            <p className="text-lg font-bold mt-0.5">{chapter.title}</p>
            <p className="mt-3 text-sm leading-relaxed text-gray-100">{chapter.intro}</p>
            <button type="button" className="mt-4 w-full rounded-xl bg-gold-400 text-ink-950 font-bold py-3">はじめる</button>
          </div>
        </div>
      )}

      {/* 間違えたときの案内 */}
      {popup && (
        <div className="fixed inset-x-0 bottom-0 z-40 p-3 pointer-events-none">
          <div className={`pointer-events-auto animate-pop mx-auto ${isPc ? 'max-w-lg' : 'max-w-md'} rounded-2xl bg-white text-gray-900 shadow-2xl p-4 border-t-4 border-gold-500`}>
            <p className="font-bold text-[15px]">⚠ {popup.title}</p>
            <p className="mt-1 text-sm leading-relaxed text-gray-700">{popup.body}</p>
            <button type="button" onClick={() => setPopup(null)} className="mt-3 w-full rounded-xl bg-gray-900 text-white font-bold py-2.5">わかった</button>
          </div>
        </div>
      )}
    </div>
  );
}
