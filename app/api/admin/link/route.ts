// ワンタイムリンクの発行(管理者だけ)。発行した時点から、その人の日数だけ入れる(期限なしの人は期限なし)
//   リンク自体は1回使うと無効。使う前の有効時間は Supabase の設定(Auth → Email OTP Expiration)に従う
import { NextResponse } from 'next/server';
import { currentAccess } from '@/lib/access';
import { supabaseAdmin } from '@/lib/supabase/server';

export const dynamic = 'force-dynamic';

export async function POST(req: Request) {
  const acc = await currentAccess();
  if (!acc.admin) return NextResponse.json({ error: '権限がありません' }, { status: 403 });
  const { id } = await req.json().catch(() => ({}));
  const admin = supabaseAdmin();
  const { data: l } = await admin.from('guide_learners').select('*').eq('id', id).maybeSingle();
  if (!l) return NextResponse.json({ error: '見つかりません' }, { status: 404 });
  const { data, error } = await admin.auth.admin.generateLink({ type: 'magiclink', email: l.email });
  if (error || !data?.properties?.hashed_token) return NextResponse.json({ error: error?.message || 'リンクを作れませんでした' }, { status: 500 });
  const now = new Date();
  const until = l.access_days ? new Date(now.getTime() + l.access_days * 86400000).toISOString() : null;
  await admin.from('guide_learners').update({ link_issued_at: now.toISOString(), access_until: until, updated_at: now.toISOString() }).eq('id', id);
  const site = process.env.NEXT_PUBLIC_SITE_URL || new URL(req.url).origin;
  const link = `${site}/auth/confirm?token_hash=${encodeURIComponent(data.properties.hashed_token)}&type=email`;
  return NextResponse.json({ link, access_until: until });
}
