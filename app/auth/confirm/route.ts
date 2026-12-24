// 管理画面で発行したリンク(?token_hash=...)を開いたとき。ログインして、期限内なら一覧へ
import { NextResponse, type NextRequest } from 'next/server';
import { supabaseServer, supabaseAdmin } from '@/lib/supabase/server';
import { isActive, isAdminEmail, LEARNER_COLS, type Learner } from '@/lib/access';

export const dynamic = 'force-dynamic';

export async function GET(req: NextRequest) {
  const url = new URL(req.url);
  const token_hash = url.searchParams.get('token_hash');
  const to = (p: string) => NextResponse.redirect(new URL(p, url.origin));
  if (!token_hash) return to('/login?e=link');
  const sb = supabaseServer();
  const { data, error } = await sb.auth.verifyOtp({ token_hash, type: 'email' });
  if (error || !data.user?.email) return to('/login?e=link');
  const email = data.user.email;
  if (isAdminEmail(email)) return to('/');
  const { data: row } = await supabaseAdmin().from('guide_learners').select(LEARNER_COLS).ilike('email', email).maybeSingle();
  if (!row) { await sb.auth.signOut(); return to('/login?e=notfound'); }
  if (!isActive(row as Learner)) { await sb.auth.signOut(); return to('/login?e=expired'); }
  return to('/');
}
