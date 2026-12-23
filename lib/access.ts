// 誰が何を見られるか。
//   学習者: guide_learners の行があり、期限内(access_until が空=期限なし、または今より後)の人。見られるのは courses のコースだけ
//   管理者: 環境変数 GUIDE_ADMIN_EMAILS(カンマ区切り)に入っているメールの人だけ
import { supabaseServer, supabaseAdmin } from '@/lib/supabase/server';
import { COURSE_IDS } from '@/lib/courses';

export type Learner = { id: string; name: string; email: string; courses: string[]; access_days: number | null; access_until: string | null };

export function isAdminEmail(email?: string | null) {
  const list = (process.env.GUIDE_ADMIN_EMAILS || '').split(',').map((s) => s.trim().toLowerCase()).filter(Boolean);
  return !!email && list.includes(email.toLowerCase());
}

export function isActive(l: Pick<Learner, 'access_until'>, now = new Date()) {
  return !l.access_until || new Date(l.access_until).getTime() > now.getTime();
}

// ログイン中の人と、その人が見られるコース
export async function currentAccess(): Promise<{ email: string | null; admin: boolean; learner: Learner | null; courses: string[]; expired: boolean }> {
  // 手元の画面確認用(next dev のときだけ。本番のビルドでは NODE_ENV が production なので通らない)
  if (process.env.NODE_ENV !== 'production' && process.env.GUIDE_LOCAL_PREVIEW === '1') {
    return { email: 'preview@local', admin: true, learner: { id: 'preview', name: '仙台 太郎', email: 'preview@local', courses: COURSE_IDS, access_days: null, access_until: null }, courses: COURSE_IDS, expired: false };
  }
  const sb = supabaseServer();
  const { data: { user } } = await sb.auth.getUser();
  const email = user?.email || null;
  if (!email) return { email: null, admin: false, learner: null, courses: [], expired: false };
  const admin = isAdminEmail(email);
  const { data } = await supabaseAdmin().from('guide_learners').select('id, name, email, courses, access_days, access_until')
    .ilike('email', email).maybeSingle();
  const learner = (data as Learner) || null;
  if (admin) return { email, admin, learner, courses: COURSE_IDS, expired: false };
  if (!learner) return { email, admin, learner: null, courses: [], expired: false };
  if (!isActive(learner)) return { email, admin, learner, courses: [], expired: true };
  return { email, admin, learner, courses: (learner.courses || []).filter((c) => COURSE_IDS.includes(c)), expired: false };
}
