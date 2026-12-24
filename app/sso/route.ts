// 勤怠アプリの「操作ガイド」ボタンから来たとき(/sso?t=<合図>)。合図を確かめて、その社員としてログインし一覧へ(2026-12-23)
//   1. 署名・期限を確かめる(lib/sso.ts の verifySsoToken)
//   2. 同じ合図の2回目は断る(guide_sso_used に jti を入れる。入れられなければ使用済み)
//   3. guide_learners の行を決める(findOrCreateLearner)
//      社員番号(employee_id)で探す → 無ければ名札アドレス(ssoEmail)で探して社員番号を入れ直す → それも無ければ作る
//      管理者が先に社員番号つきで登録していた人(新人)は、その行にまとまる(ログインのメールもその行のもの)
//   4. auto_courses と is_guide_admin(管理画面を使えるか)を勤怠の属性から作り直し、sso_until = 今 + SSO_DAYS 日
//   5. ログイン用ユーザーを決める(ensureAuthUser)。行の auth_user_id が無い・消えている → 作る。「もうある」ならメールで探して紐づける
//   6. ログイン(signIn)。毎回、使い捨ての長いパスワード(誰にも見せない・毎回変わる)を設定して、サーバーの中でそのパスワードでログインする
//      (2026-12-24: マジックリンクの token をサーバーの中で使う方式は、Supabase に「無効か期限切れ」と断られることがあったため替えた)
//      GUIDE_ADMIN_EMAILS の人(/admin/login のパスワードを持つ人)だけは、パスワードを変えないようにマジックリンクの方式で入る
import { NextResponse, type NextRequest } from 'next/server';
import { randomBytes } from 'crypto';
import type { SupabaseClient } from '@supabase/supabase-js';
import { supabaseServer, supabaseAdmin } from '@/lib/supabase/server';
import { verifySsoToken, coursesFor, isGuideAdmin, ssoEmail, SSO_DAYS } from '@/lib/sso';
import { isAdminEmail } from '@/lib/access';

export const dynamic = 'force-dynamic';

type Row = { id: string; email: string; name: string; courses: string[] | null; auth_user_id: string | null };
const ROW_COLS = 'id, email, name, courses, auth_user_id';

// 3. 学習者の行
async function findOrCreateLearner(admin: SupabaseClient, employeeId: string, name: string): Promise<{ row: Row | null; error?: string }> {
  const byEmp = async () => admin.from('guide_learners').select(ROW_COLS).eq('employee_id', employeeId).maybeSingle();
  const email = ssoEmail(employeeId);
  const byEmail = async () => admin.from('guide_learners').select(ROW_COLS).ilike('email', email).maybeSingle();
  let r = await byEmp();
  if (r.error) return { row: null, error: '取得エラー: ' + r.error.message };
  if (r.data) return { row: r.data as Row };
  // 社員番号で見つからない: 名札アドレスの行が残っていれば、そこに社員番号を入れ直す
  r = await byEmail();
  if (r.error) return { row: null, error: '取得エラー: ' + r.error.message };
  if (r.data) {
    const { error } = await admin.from('guide_learners').update({ employee_id: employeeId }).eq('id', (r.data as Row).id);
    if (error) return { row: null, error: '社員番号の更新エラー: ' + error.message };
    return { row: r.data as Row };
  }
  const { error: iErr } = await admin.from('guide_learners').insert({ name: name || employeeId, email, employee_id: employeeId, courses: [], access_days: null, source: 'sso' });
  if (iErr && !/duplicate/i.test(iErr.message)) return { row: null, error: '登録エラー: ' + iErr.message };
  // 作れた、または同時に押した別の処理が先に作った
  r = await byEmp();
  if (!r.data) r = await byEmail();
  return r.data ? { row: r.data as Row } : { row: null, error: '登録後に見つからない' };
}

// ログイン用ユーザーをメールで探す(admin/learners の findAuthUserId と同じ探し方)
async function findAuthUserId(admin: SupabaseClient, email: string): Promise<string | null> {
  const e = email.toLowerCase();
  for (let page = 1; page <= 20; page++) {
    const { data, error } = await admin.auth.admin.listUsers({ page, perPage: 200 });
    if (error || !data?.users?.length) return null;
    const u = data.users.find((x) => (x.email || '').toLowerCase() === e);
    if (u) return u.id;
    if (data.users.length < 200) return null;
  }
  return null;
}

// 5. ログイン用ユーザー
async function ensureAuthUser(admin: SupabaseClient, row: Row): Promise<{ uid: string | null; error?: string }> {
  if (row.auth_user_id) {
    const { data, error } = await admin.auth.admin.getUserById(row.auth_user_id);
    if (!error && data?.user && (data.user.email || '').toLowerCase() === row.email.toLowerCase()) return { uid: data.user.id };
  }
  // 無い・消えている・別のメールのユーザーを指している → 作る。「もうある」ならメールで探す
  let uid: string | null = null;
  const { data: cu, error: cErr } = await admin.auth.admin.createUser({ email: row.email, email_confirm: true });
  if (cu?.user?.id) uid = cu.user.id;
  else if (cErr && /already|registered|exists/i.test(cErr.message)) uid = await findAuthUserId(admin, row.email);
  else return { uid: null, error: 'ユーザー作成エラー: ' + (cErr?.message || '不明') };
  if (!uid) return { uid: null, error: 'ユーザーが見つからない' };
  const { error } = await admin.from('guide_learners').update({ auth_user_id: uid }).eq('id', row.id);
  if (error) return { uid: null, error: 'ユーザーの紐づけエラー: ' + error.message };
  return { uid };
}

// 6. ログイン
async function signIn(admin: SupabaseClient, uid: string, email: string): Promise<string | null> {
  const sb = supabaseServer();
  if (isAdminEmail(email)) {
    // /admin/login のパスワードを変えないため、この人だけマジックリンクの token で入る
    const { data: gl, error: gErr } = await admin.auth.admin.generateLink({ type: 'magiclink', email });
    if (gErr || !gl?.properties?.hashed_token) return 'リンク作成エラー: ' + (gErr?.message || '不明');
    const { error } = await sb.auth.verifyOtp({ token_hash: gl.properties.hashed_token, type: 'email' });
    return error ? 'ログインエラー(リンク): ' + error.message : null;
  }
  // 使い捨てのパスワード(大文字・小文字・数字・記号を必ず含む。Supabase のパスワード条件を厳しくしていても通るように)
  const password = randomBytes(32).toString('base64url') + 'Aa1!';
  const { error: uErr } = await admin.auth.admin.updateUserById(uid, { password, email_confirm: true });
  if (uErr) return 'パスワード設定エラー: ' + uErr.message;
  const { error } = await sb.auth.signInWithPassword({ email, password });
  return error ? 'ログインエラー: ' + error.message : null;
}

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

  // 3. 学習者の行
  const { row, error: rErr } = await findOrCreateLearner(admin, c.id, c.name);
  if (!row) { console.error('[sso]', rErr); return to('/login?e=sso'); }

  // 4. 自動のコース・管理者・期限
  const now = new Date();
  const auto = coursesFor(c);
  const guideAdmin = isGuideAdmin(c);
  const { error: pErr } = await admin.from('guide_learners').update({
    auto_courses: auto, is_guide_admin: guideAdmin, name: c.name || row.name,
    sso_until: new Date(now.getTime() + SSO_DAYS * 86400000).toISOString(), last_sso_at: now.toISOString(), updated_at: now.toISOString(),
  }).eq('id', row.id);
  if (pErr) { console.error('[sso] 更新エラー:', pErr.message); return to('/login?e=sso'); }
  if (!guideAdmin && auto.length === 0 && (!row.courses || row.courses.length === 0)) return to('/login?e=sso_nocourse');

  // 5. ログイン用ユーザー
  const { uid, error: aErr } = await ensureAuthUser(admin, row);
  if (!uid) { console.error('[sso]', aErr); return to('/login?e=sso'); }

  // 6. ログイン
  const sErr = await signIn(admin, uid, row.email);
  if (sErr) { console.error('[sso]', sErr); return to('/login?e=sso'); }
  return to('/');
}
