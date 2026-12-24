'use client';
// 管理画面: 使う人を「名前・メールアドレス」で登録し、見られるコース(学習権限)と入れる日数を付ける。リンクを発行して渡す
//   勤怠から入った社員(既存社員)は自動でここに並ぶ。コースは勤怠の権限から自動(auto_courses)。ここで付けたコースは追加分になる
//   新人を社員番号つきで登録しておくと、勤怠のアカウントができて勤怠から入ったときに同じ行にまとまる
import { useEffect, useState } from 'react';
import Link from 'next/link';
import type { CourseMeta } from '@/lib/courses';

type Learner = { id: string; name: string; email: string; employee_id: string | null; source: string; courses: string[]; auto_courses: string[]; access_days: number | null; access_until: string | null; link_issued_at: string | null; sso_until: string | null; last_sso_at: string | null; is_guide_admin: boolean };
const empty = { id: '', name: '', email: '', employee_id: '', courses: [] as string[], auto: [] as string[], days: '7', unlimited: false };
// 勤怠から入った人のログイン用の名札アドレス(lib/sso.ts の ssoEmail)。本物のメールではないので、リンク発行は出さない
const isSsoEmail = (e: string) => /@sso\.guide\.on-s\.co\.jp$/.test(e);

const fmt = (iso: string | null) => { if (!iso) return ''; const d = new Date(iso); return `${d.getFullYear()}/${d.getMonth() + 1}/${d.getDate()} ${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`; };

export default function AdminPanel({ courses }: { courses: CourseMeta[] }) {
  const [list, setList] = useState<Learner[]>([]);
  const [form, setForm] = useState({ ...empty });
  const [msg, setMsg] = useState<{ ok?: string; err?: string } | null>(null);
  const [link, setLink] = useState<{ name: string; url: string; until: string | null } | null>(null);
  const [busy, setBusy] = useState(false);
  const [q, setQ] = useState('');

  const load = async () => {
    const r = await fetch('/api/admin/learners'); const j = await r.json();
    if (r.ok) setList(j.learners || []); else setMsg({ err: j.error });
  };
  useEffect(() => { load(); }, []);

  const toggle = (id: string) => setForm((f) => ({ ...f, courses: f.courses.includes(id) ? f.courses.filter((c) => c !== id) : [...f.courses, id] }));
  const edit = (l: Learner) => { setForm({ id: l.id, name: l.name, email: l.email, employee_id: l.employee_id || '', courses: l.courses || [], auto: l.auto_courses || [], days: String(l.access_days ?? 7), unlimited: l.access_days === null }); setMsg(null); window.scrollTo({ top: 0, behavior: 'smooth' }); };

  const save = async () => {
    setBusy(true); setMsg(null);
    const r = await fetch('/api/admin/learners', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ id: form.id || undefined, name: form.name, email: form.email, employee_id: form.employee_id, courses: form.courses, access_days: form.unlimited ? null : Number(form.days) }) });
    const j = await r.json(); setBusy(false);
    if (!r.ok) { setMsg({ err: j.error }); return; }
    setMsg({ ok: form.id ? '変更しました' : '登録しました。「リンク発行」でリンクを作って渡してください。' }); setForm({ ...empty }); load();
  };

  const issue = async (l: Learner) => {
    setBusy(true);
    const r = await fetch('/api/admin/link', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ id: l.id }) });
    const j = await r.json(); setBusy(false);
    if (!r.ok) { setMsg({ err: j.error }); return; }
    setLink({ name: l.name, url: j.link, until: j.access_until }); load();
  };

  const remove = async (l: Learner) => {
    const note = l.employee_id ? '\n※勤怠アプリにログインできる人は、次に勤怠の「操作ガイド」を押すと自動で登録し直されます(追加で付けたコースは消えます)。' : '';
    if (!window.confirm(`${l.name} さんを削除しますか?\n削除すると、この人はガイドに入れなくなります。元に戻せません。${note}`)) return;
    setBusy(true);
    const r = await fetch(`/api/admin/learners?id=${encodeURIComponent(l.id)}`, { method: 'DELETE' });
    const j = await r.json(); setBusy(false);
    if (!r.ok) { setMsg({ err: j.error }); return; }
    setMsg(j.warning ? { err: j.warning } : { ok: `${l.name} さんを削除しました` });
    if (form.id === l.id) setForm({ ...empty });
    load();
  };

  const status = (l: Learner) => {
    const ssoOn = !!l.sso_until && new Date(l.sso_until).getTime() > Date.now();
    if (ssoOn) return { t: `勤怠から入れる(最終 ${fmt(l.last_sso_at)})`, c: 'bg-emerald-500/20 text-emerald-200' };
    if (l.sso_until && !l.link_issued_at) return { t: '勤怠から30日入っていない', c: 'bg-red-500/20 text-red-200' };
    if (!l.link_issued_at) return { t: 'リンク未発行', c: 'bg-white/10 text-gray-200' };
    if (!l.access_until) return { t: '期限なし', c: 'bg-emerald-500/20 text-emerald-200' };
    const left = new Date(l.access_until).getTime() - Date.now();
    if (left <= 0) return { t: '期限切れ', c: 'bg-red-500/20 text-red-200' };
    return { t: `${fmt(l.access_until)} まで`, c: 'bg-gold-400/15 text-gold-400' };
  };

  return (
    <div className="min-h-screen bg-ink-950">
      <header className="bg-ink-900 border-b border-white/10">
        <div className="max-w-5xl mx-auto px-5 py-3 flex items-center gap-3">
          <h1 className="text-lg font-bold flex-1">操作ガイド 管理</h1>
          <Link href="/" className="text-sm bg-white/10 rounded-lg px-3 py-1.5">ガイドを見る</Link>
        </div>
      </header>
      <main className="max-w-5xl mx-auto px-5 py-5 grid md:grid-cols-[380px_1fr] gap-5">
        {/* 登録・変更 */}
        <section className="rounded-2xl bg-ink-900 border border-white/10 p-4 h-fit md:sticky md:top-4">
          <h2 className="font-bold mb-3 border-l-4 border-gold-400 pl-2">{form.id ? '登録内容の変更' : '使う人の登録'}</h2>
          <label className="block text-xs text-gray-300 mb-1">名前</label>
          <input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} className="w-full rounded-xl bg-ink-800 px-3 py-2 outline-none ring-1 ring-white/10 focus:ring-gold-400 mb-3" />
          <label className="block text-xs text-gray-300 mb-1">メールアドレス</label>
          <input value={form.email} disabled={!!form.id} onChange={(e) => setForm({ ...form, email: e.target.value })} className="w-full rounded-xl bg-ink-800 px-3 py-2 outline-none ring-1 ring-white/10 focus:ring-gold-400 mb-3 disabled:opacity-60" />
          <label className="block text-xs text-gray-300 mb-1">社員番号(分かれば。勤怠から入ったとき、この登録にまとまります)</label>
          <input value={form.employee_id} onChange={(e) => setForm({ ...form, employee_id: e.target.value })} className="w-full rounded-xl bg-ink-800 px-3 py-2 outline-none ring-1 ring-white/10 focus:ring-gold-400 mb-3" />
          {form.auto.length > 0 && (
            <div className="mb-3">
              <p className="text-xs text-gray-300 mb-1">勤怠の権限から自動で見られるコース(ここでは変えられません)</p>
              <div className="flex flex-wrap gap-1">
                {form.auto.map((id) => { const c = courses.find((x) => x.id === id); return c ? <span key={id} className="text-[11px] rounded-md bg-emerald-500/20 text-emerald-100 px-1.5 py-0.5">{c.app}・{c.title}</span> : null; })}
              </div>
            </div>
          )}
          <p className="text-xs text-gray-300 mb-1">{form.auto.length > 0 ? '追加で見せるコース' : '学習権限(見られるコース)'}</p>
          {(['勤怠', '経費'] as const).map((app) => (
            <div key={app} className="mb-2">
              <p className="text-[11px] text-gold-400 font-bold mb-1">{app}アプリ</p>
              <div className="grid grid-cols-2 gap-1.5">
                {courses.filter((c) => c.app === app).map((c) => (
                  <label key={c.id} className={`flex items-center gap-2 rounded-lg px-2 py-1.5 text-sm cursor-pointer ring-1 ${form.courses.includes(c.id) ? 'bg-gold-400/15 ring-gold-400/60' : 'bg-white/5 ring-white/10'}`}>
                    <input type="checkbox" checked={form.courses.includes(c.id)} onChange={() => toggle(c.id)} className="accent-amber-400" />
                    <span>{c.title}{c.device === 'pc' && <span className="text-[10px] text-gray-300 ml-1">PC</span>}</span>
                  </label>
                ))}
              </div>
            </div>
          ))}
          <p className="text-xs text-gray-300 mt-3 mb-1">リンクから入れる日数(リンクを発行した時点から。勤怠から入る人には関係ありません)</p>
          <div className="flex items-center gap-2">
            <input type="number" min={1} max={3650} value={form.days} disabled={form.unlimited} onChange={(e) => setForm({ ...form, days: e.target.value })}
              className="w-24 rounded-xl bg-ink-800 px-3 py-2 outline-none ring-1 ring-white/10 focus:ring-gold-400 disabled:opacity-40" />
            <span className="text-sm">日</span>
            <label className="ml-3 flex items-center gap-1.5 text-sm cursor-pointer">
              <input type="checkbox" checked={form.unlimited} onChange={(e) => setForm({ ...form, unlimited: e.target.checked })} className="accent-amber-400" />期限なし
            </label>
          </div>
          {msg?.err && <p className="mt-3 text-sm text-red-200 bg-red-500/15 rounded-lg px-3 py-2">{msg.err}</p>}
          {msg?.ok && <p className="mt-3 text-sm text-emerald-200 bg-emerald-500/15 rounded-lg px-3 py-2">{msg.ok}</p>}
          <div className="flex gap-2 mt-4">
            {form.id && <button type="button" onClick={() => setForm({ ...empty })} className="flex-1 rounded-xl bg-white/10 py-2.5 text-sm font-bold">やめる</button>}
            <button type="button" disabled={busy} onClick={save} className="flex-[2] rounded-xl bg-gold-400 text-ink-950 py-2.5 font-bold disabled:opacity-50">{form.id ? '変更を保存' : '登録する'}</button>
          </div>
        </section>

        {/* 一覧 */}
        <section>
          <h2 className="font-bold mb-3">登録している人 <span className="text-sm text-gray-300">{list.length}人</span></h2>
          <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="名前・社員番号で絞り込み" className="w-full rounded-xl bg-ink-800 px-3 py-2 outline-none ring-1 ring-white/10 focus:ring-gold-400 mb-3 text-sm" />
          <div className="space-y-2">
            {list.filter((l) => !q.trim() || `${l.name} ${l.employee_id || ''}`.toLowerCase().includes(q.trim().toLowerCase())).map((l) => {
              const s = status(l);
              return (
                <div key={l.id} className="rounded-2xl bg-ink-900 border border-white/10 p-3.5">
                  <div className="flex items-start gap-3">
                    <div className="flex-1 min-w-0">
                      <p className="font-bold">{l.name}{l.employee_id && <span className="ml-2 text-xs text-gray-300 font-normal">社員番号 {l.employee_id}</span>}{l.is_guide_admin && <span title="勤怠の経費管理者・現場経費承認者" className="ml-2 text-[11px] rounded-md bg-gold-400/20 text-gold-400 px-1.5 py-0.5 font-normal">管理者</span>}</p>
                      <p className="text-xs text-gray-300 truncate">{isSsoEmail(l.email) ? '勤怠アプリから登録' : l.email}</p>
                    </div>
                    <span className={`text-[11px] font-bold rounded-full px-2 py-1 ${s.c}`}>{s.t}</span>
                  </div>
                  <div className="flex flex-wrap gap-1 mt-2">
                    {(l.auto_courses || []).map((id) => { const c = courses.find((x) => x.id === id); return c ? <span key={'a' + id} title="勤怠の権限から自動" className="text-[11px] rounded-md bg-emerald-500/20 text-emerald-100 px-1.5 py-0.5">{c.app}・{c.title}</span> : null; })}
                    {(l.courses || []).filter((id) => !(l.auto_courses || []).includes(id)).map((id) => { const c = courses.find((x) => x.id === id); return c ? <span key={id} className="text-[11px] rounded-md bg-white/10 px-1.5 py-0.5">{c.app}・{c.title}</span> : null; })}
                    {(!l.courses || l.courses.length === 0) && (!l.auto_courses || l.auto_courses.length === 0) && <span className="text-[11px] text-red-200">コース未設定</span>}
                  </div>
                  <div className="flex gap-2 mt-3">
                    <button type="button" onClick={() => edit(l)} className="rounded-lg bg-white/10 px-3 py-1.5 text-sm">変更</button>
                    {!isSsoEmail(l.email) && <button type="button" disabled={busy} onClick={() => issue(l)} className="rounded-lg bg-gold-400 text-ink-950 font-bold px-3 py-1.5 text-sm disabled:opacity-50">リンク発行</button>}
                    <button type="button" disabled={busy} onClick={() => remove(l)} className="rounded-lg bg-red-500/20 text-red-100 px-3 py-1.5 text-sm disabled:opacity-50">削除</button>
                    {!isSsoEmail(l.email) && <span className="ml-auto self-center text-[11px] text-gray-400">{l.access_days ? `${l.access_days}日` : '期限なし'}</span>}
                  </div>
                </div>
              );
            })}
          </div>
        </section>
      </main>

      {/* 発行したリンク */}
      {link && (
        <div className="fixed inset-0 z-40 bg-black/60 flex items-center justify-center p-5">
          <div className="w-full max-w-lg rounded-2xl bg-ink-900 border border-gold-400/50 p-5">
            <p className="font-bold">{link.name} さんのリンク</p>
            <p className="text-xs text-gray-300 mt-1">このリンクは1回だけ使えます。{link.until ? `ガイドに入れるのは ${fmt(link.until)} までです。` : 'ガイドに入れる期限はありません。'}</p>
            <textarea readOnly value={link.url} className="mt-3 w-full h-24 rounded-xl bg-ink-800 p-2 text-xs break-all outline-none" />
            <div className="flex gap-2 mt-3">
              <button type="button" onClick={() => navigator.clipboard.writeText(link.url)} className="flex-1 rounded-xl bg-gold-400 text-ink-950 font-bold py-2.5">コピー</button>
              <button type="button" onClick={() => setLink(null)} className="flex-1 rounded-xl bg-white/10 font-bold py-2.5">閉じる</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
