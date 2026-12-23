import { redirect } from 'next/navigation';
import { currentAccess } from '@/lib/access';
import { COURSES } from '@/lib/courses';
import AdminPanel from '@/components/AdminPanel';

export const dynamic = 'force-dynamic';

export default async function AdminPage() {
  const acc = await currentAccess();
  if (!acc.admin) redirect('/admin/login');
  return <AdminPanel courses={COURSES} />;
}
