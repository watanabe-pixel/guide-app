import { redirect } from 'next/navigation';
import { currentAccess } from '@/lib/access';
import { summaries } from '@/lib/courses';
import Home from '@/components/Home';

export const dynamic = 'force-dynamic';

export default async function Page({ searchParams }: { searchParams: { course?: string } }) {
  const acc = await currentAccess();
  if (!acc.email) redirect('/login');
  if (acc.expired) redirect('/login?e=expired');
  const groups = summaries(acc.courses);
  return <Home name={acc.learner?.name || (acc.admin ? '管理者' : '')} admin={acc.admin} groups={groups} initialCourse={searchParams.course || ''} />;
}
