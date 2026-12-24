// 誰が何を見られるか。
//   入り方は2つ(同じ guide_learners の1行にまとまる):
//     ① 勤怠から入る(既存社員): 勤怠のポータル/承認者モードの「操作ガイド」→ /sso。auto_courses(勤怠の属性から自動)を sso_until まで見られる
//     ② 管理者が発行したリンクで入る(勤怠のアカウントがまだ無い新人など): courses(管理画面で付けたコース)を access_until まで見られる
//   courses は「管理者が付けたコース」。勤怠から入った人にも追加で付けられる(研修中だけ別のコースも見せる、など)
//   見られるコース = (①の期間内なら auto_courses) ∪ (①か②の期間内なら courses)
//   管理者(管理画面を使える人。全コースを見られる)は2通り:
//     ・環境変数 GUIDE_ADMIN_EMAILS(カンマ区切り)に入っているメールの人(/admin/login のメール+パスワードで入る)
//     ・勤怠から入った人のうち、経費管理者か現場経費承認者(is_guide_admin。勤怠から入るたびに作り直す)。勤怠から入った期間(sso_until)の中だけ
import { supabaseServer, supabaseAdmin } from '@/lib/supabase/server';
import { COURSE_IDS } from '@/lib/courses';

export type Learner = {
  id: string; name: string; email: string; employee_id: string | null;
  courses: string[]; auto_courses: string[];
  access_days: number | null; access_until: string | null; link_issued_at: string | null;
  sso_until: string | null; is_guide_admin: boolean;
};
export const LEARNER_COLS = 'id, name, email, employee_id, courses, auto_courses, access_days, access_until, link_issued_at, sso_until, is_guide_admin';

export function isAdminEmail(email?: string | null) {
  const list = (process.env.GUIDE_ADMIN_EMAILS || '').split(',').map((s) => s.trim().toLowerCase()).filter(Boolean);
  return !!email && list.includes(email.toLowerCase());
}

// リンク(②)の期間内か: リンクを発行していて、期限なし(access_until が空)か期限前
export function linkActive(l: Pick<Learner, 'access_until' | 'link_issued_at'>, now = new Date()) {
  return !!l.link_issued_at && (!l.access_until || new Date(l.access_until).getTime() > now.getTime());
}
// 勤怠から入った(①)期間内か
export function ssoActive(l: Pick<Learner, 'sso_until'>, now = new Date()) {
  return !!l.sso_until && new Date(l.sso_until).getTime() > now.getTime();
}
// その人が今見られるコース(期間切れなら空)
export function effectiveCourses(l: Learner, now = new Date()): string[] {
  const sso = ssoActive(l, now), link = linkActive(l, now);
  const s = new Set<string>();
  if (sso) (l.auto_courses || []).forEach((c) => s.add(c));
  if (sso || link) (l.courses || []).forEach((c) => s.add(c));
  return COURSE_IDS.filter((c) => s.has(c));
}
export function isActive(l: Learner, now = new Date()) {
  return ssoActive(l, now) || linkActive(l, now);
}

// ログイン中の人と、その人が見られるコース
export async function currentAccess(): Promise<{ email: string | null; admin: boolean; learner: Learner | null; courses: string[]; expired: boolean }> {
  // 手元の画面確認用(next dev のときだけ。本番のビルドでは NODE_ENV が production なので通らない)
  if (process.env.NODE_ENV !== 'production' && process.env.GUIDE_LOCAL_PREVIEW === '1') {
    return { email: 'preview@local', admin: true, learner: { id: 'preview', name: '仙台 太郎', email: 'preview@local', employee_id: null, courses: COURSE_IDS, auto_courses: [], access_days: null, access_until: null, link_issued_at: null, sso_until: null, is_guide_admin: false }, courses: COURSE_IDS, expired: false };
  }
  const sb = supabaseServer();
  const { data: { user } } = await sb.auth.getUser();
  const email = user?.email || null;
  if (!email) return { email: null, admin: false, learner: null, courses: [], expired: false };
  const { data } = await supabaseAdmin().from('guide_learners').select(LEARNER_COLS).ilike('email', email).maybeSingle();
  const learner = (data as Learner) || null;
  const admin = isAdminEmail(email) || (!!learner && learner.is_guide_admin === true && ssoActive(learner));
  if (admin) return { email, admin, learner, courses: COURSE_IDS, expired: false };
  if (!learner) return { email, admin, learner: null, courses: [], expired: false };
  if (!isActive(learner)) return { email, admin, learner, courses: [], expired: true };
  return { email, admin, learner, courses: effectiveCourses(learner), expired: false };
}
