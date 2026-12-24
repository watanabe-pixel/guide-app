import { redirect } from 'next/navigation';
import { currentAccess, ssoActive } from '@/lib/access';
import { summaries } from '@/lib/courses';
import Home from '@/components/Home';

export const dynamic = 'force-dynamic';

export default async function Page({ searchParams }: { searchParams: { course?: string } }) {
  const acc = await currentAccess();
  if (!acc.email) redirect('/login');
  if (acc.expired) redirect('/login?e=expired');
  const groups = summaries(acc.courses);
  // 勤怠から入った人(勤怠から入った期間の中)だけ「統合ポータルへ戻る」を出す。リンクで入った新人・/admin/login の管理者には出さない
  const fromKintai = !!acc.learner && ssoActive(acc.learner);
  return <Home name={acc.learner?.name || (acc.admin ? '管理者' : '')} admin={acc.admin} groups={groups} initialCourse={searchParams.course || ''} fromKintai={fromKintai} />;
}
