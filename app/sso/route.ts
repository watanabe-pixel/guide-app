// 勤怠アプリの「操作ガイド」ボタンから来たとき(/sso?t=<合図>)。合図を確かめて、その社員としてログインし一覧へ(2026-12-23)
//   1. 署名・期限を確かめる(lib/sso.ts の verifySsoToken)
//   2. 同じ合図の2回目は断る(guide_sso_used に jti を入れる。入れられなければ使用済み)
//   3. guide_learners を社員番号(employee_id)で探す。無ければ作る(ログイン用のメールは ssoEmail の名札)
//      管理者が先に社員番号つきで登録していた人(新人)は、その行にまとまる(ログインのメールもその行のもの)
//   4. auto_courses と is_guide_admin(管理画面を使えるか)を勤怠の属性から作り直し、sso_until = 今 + SSO_DAYS 日
//   5. ログイン用ユーザーが無ければ作り、マジックリンクの token をサーバーの中で使ってログインする
import { NextResponse, type NextRequest } from 'next/server';
import { supabaseServer, supabaseAdmin } from '@/lib/supabase/server';
import { verifySsoToken, coursesFor, isGuideAdmin, ssoEmail, SSO_DAYS } from '@/lib/sso';

export const dynamic = 'force-dynamic';

export async function GET(req: NextRequest) {
  const url = new URL(req.url);
  const to = (p: string) => NextResponse.redirect(new URL(p, url.origin));
  const v = verifySsoToken(url.searchParams.get('t') || '', process.env.GUIDE_SSO_SECRET || '');
  if (!v.ok) { console.warn('[sso] 合図が正しくない:', v.reason); return to(`/login?e=${v.reason === 'expired' ? 'sso_expired' : 'sso'}`); }
  const c = v.claims;
  const admin = supabaseAdmin();

  // 2. 使用済みの合図を断る(古い記録は1日で消す)
  const { error: uErr } = await admin.from('guide_sso_used').insert({ jti: c.jti });
  if (uErr) { console.warn('[sso] 使用済み/記録エラー:', uErr.message); return to('/login?e=sso_expired'); }
  await admin.from('guide_sso_used').delete().lt('used_at', new Date(Date.now() - 86400000).toISOString());

  // 3〜4. 学習者の行
  const now = new Date();
  const auto = coursesFor(c);
  const guideAdmin = isGuideAdmin(c);
  const patch = { auto_courses: auto, is_guide_admin: guideAdmin, sso_until: new Date(now.getTime() + SSO_DAYS * 86400000).toISOString(), last_sso_at: now.toISOString(), updated_at: now.toISOString() };
  const { data: found, error: fErr } = await admin.from('guide_learners').select('id, email, name, courses').eq('employee_id', c.id).maybeSingle();
  if (fErr) { console.error('[sso] 取得エラー:', fErr.message); return to('/login?e=sso'); }
  let email: string;
  if (found) {
    email = found.email;
    const { error } = await admin.from('guide_learners').update({ ...patch, name: c.name || found.name }).eq('id', found.id);
    if (error) { console.error('[sso] 更新エラー:', error.message); return to('/login?e=sso'); }
  } else {
    email = ssoEmail(c.id);
    const { error } = await admin.from('guide_learners').insert({ ...patch, name: c.name || c.id, email, employee_id: c.id, courses: [], access_days: null, source: 'sso' });
    if (error && !/duplicate/i.test(error.message)) { console.error('[sso] 登録エラー:', error.message); return to('/login?e=sso'); }
    if (error) await admin.from('guide_learners').update(patch).eq('employee_id', c.id); // 同時に2回押したときの後着
  }
  const { data: me } = await admin.from('guide_learners').select('id, courses, auth_user_id').eq('employee_id', c.id).maybeSingle();
  if (!me) return to('/login?e=sso');
  if (!guideAdmin && auto.length === 0 && (!me.courses || me.courses.length === 0)) return to('/login?e=sso_nocourse');

  // 5. ログイン
  if (!me.auth_user_id) {
    const { data: cu, error: cErr } = await admin.auth.admin.createUser({ email, email_confirm: true });
    if (cErr && !/already|registered|exists/i.test(cErr.message)) { console.error('[sso] ユーザー作成エラー:', cErr.message); return to('/login?e=sso'); }
    if (cu?.user?.id) await admin.from('guide_learners').update({ auth_user_id: cu.user.id }).eq('id', me.id);
  }
  const { data: gl, error: gErr } = await admin.auth.admin.generateLink({ type: 'magiclink', email });
  if (gErr || !gl?.properties?.hashed_token) { console.error('[sso] リンク作成エラー:', gErr?.message); return to('/login?e=sso'); }
  const sb = supabaseServer();
  const { error: oErr } = await sb.auth.verifyOtp({ token_hash: gl.properties.hashed_token, type: 'email' });
  if (oErr) { console.error('[sso] ログインエラー:', oErr.message); return to('/login?e=sso'); }
  return to('/');
}
