// 学習者の一覧・登録・変更(管理者だけ)
import { NextResponse } from 'next/server';
import { currentAccess, isAdminEmail } from '@/lib/access';
import { supabaseAdmin } from '@/lib/supabase/server';
import { COURSE_IDS } from '@/lib/courses';

export const dynamic = 'force-dynamic';

export async function GET() {
  const acc = await currentAccess();
  if (!acc.admin) return NextResponse.json({ error: '権限がありません' }, { status: 403 });
  const { data, error } = await supabaseAdmin().from('guide_learners').select('*').order('created_at', { ascending: false });
  if (error) return NextResponse.json({ error: error.message }, { status: 500 });
  return NextResponse.json({ learners: data });
}

export async function POST(req: Request) {
  const acc = await currentAccess();
  if (!acc.admin) return NextResponse.json({ error: '権限がありません' }, { status: 403 });
  const b = await req.json().catch(() => ({}));
  const name = String(b.name || '').trim();
  const email = String(b.email || '').trim().toLowerCase();
  const courses = Array.isArray(b.courses) ? b.courses.filter((c: string) => COURSE_IDS.includes(c)) : [];
  const days = b.access_days === null ? null : Number(b.access_days);
  // 社員番号(任意)。入れておくと、この人が後で勤怠から入ったときに同じ行にまとまる
  const employee_id = String(b.employee_id || '').trim() || null;
  if (!name) return NextResponse.json({ error: '名前を入力してください' }, { status: 400 });
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return NextResponse.json({ error: 'メールアドレスの形が正しくありません' }, { status: 400 });
  if (days !== null && !(Number.isInteger(days) && days >= 1 && days <= 3650)) return NextResponse.json({ error: '日数は1〜3650で入力してください' }, { status: 400 });

  const admin = supabaseAdmin();
  const row: any = { name, email, employee_id, courses, access_days: days, updated_at: new Date().toISOString() };
  const dupMsg = (m: string) => /employee_id/.test(m) ? 'この社員番号はもう登録されています' : /duplicate/.test(m) ? 'このメールアドレスはもう登録されています' : m;
  if (b.id) {
    // 変更: 日数を変えたら、リンク発行済みの人は発行時点から数え直す(期限なしにしたら期限を外す)
    const { data: old } = await admin.from('guide_learners').select('email, link_issued_at').eq('id', b.id).maybeSingle();
    if (!old) return NextResponse.json({ error: '見つかりません' }, { status: 404 });
    if (old.email !== email) return NextResponse.json({ error: 'メールアドレスは変えられません(別の人として登録してください)' }, { status: 400 });
    row.access_until = days === null ? null : old.link_issued_at ? new Date(new Date(old.link_issued_at).getTime() + days * 86400000).toISOString() : null;
    const { error } = await admin.from('guide_learners').update(row).eq('id', b.id);
    if (error) return NextResponse.json({ error: dupMsg(error.message) }, { status: /duplicate/.test(error.message) ? 400 : 500 });
    return NextResponse.json({ ok: true });
  }
  // 新規: ログイン用のユーザーも作る(すでにあればそのまま使う)
  const { data: cu, error: cErr } = await admin.auth.admin.createUser({ email, email_confirm: true });
  if (cErr && !/already|registered|exists/i.test(cErr.message)) return NextResponse.json({ error: cErr.message }, { status: 500 });
  row.auth_user_id = cu?.user?.id || (await findAuthUserId(email));
  const { error } = await admin.from('guide_learners').insert(row);
  if (error) return NextResponse.json({ error: dupMsg(error.message) }, { status: 400 });
  return NextResponse.json({ ok: true });
}

// ログイン用ユーザーをメールで探す(登録前から同じメールのユーザーがあった場合)
async function findAuthUserId(email: string): Promise<string | null> {
  const admin = supabaseAdmin();
  for (let page = 1; page <= 20; page++) {
    const { data, error } = await admin.auth.admin.listUsers({ page, perPage: 200 });
    if (error || !data?.users?.length) return null;
    const u = data.users.find((x) => (x.email || '').toLowerCase() === email);
    if (u) return u.id;
    if (data.users.length < 200) return null;
  }
  return null;
}

// 削除: 学習者の行と、ログイン用ユーザーを消す(ログイン中の人もこの時点で入れなくなる)
export async function DELETE(req: Request) {
  const acc = await currentAccess();
  if (!acc.admin) return NextResponse.json({ error: '権限がありません' }, { status: 403 });
  const id = new URL(req.url).searchParams.get('id');
  if (!id) return NextResponse.json({ error: 'id がありません' }, { status: 400 });
  const admin = supabaseAdmin();
  const { data: l } = await admin.from('guide_learners').select('email, auth_user_id').eq('id', id).maybeSingle();
  if (!l) return NextResponse.json({ error: '見つかりません' }, { status: 404 });
  const { error } = await admin.from('guide_learners').delete().eq('id', id);
  if (error) return NextResponse.json({ error: error.message }, { status: 500 });
  // 管理者自身のユーザーは消さない
  if (!isAdminEmail(l.email)) {
    const uid = l.auth_user_id || (await findAuthUserId(String(l.email).toLowerCase()));
    if (uid) {
      const { error: dErr } = await admin.auth.admin.deleteUser(uid);
      if (dErr) return NextResponse.json({ ok: true, warning: `登録は消しましたが、ログイン用ユーザーを消せませんでした(${dErr.message})` });
    }
  }
  return NextResponse.json({ ok: true });
}
