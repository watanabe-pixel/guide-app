import { redirect, notFound } from 'next/navigation';
import { currentAccess } from '@/lib/access';
import { loadCourse, courseMeta } from '@/lib/courses';
import Player from '@/components/Player';

export const dynamic = 'force-dynamic';

export default async function PlayPage({ params }: { params: { course: string; chapter: string } }) {
  const acc = await currentAccess();
  if (!acc.email) redirect('/login');
  if (!acc.courses.includes(params.course)) redirect('/');
  const meta = courseMeta(params.course);
  const content = loadCourse(params.course);
  if (!meta || !content) notFound();
  const list = content.chapters.filter((c) => c.pages && c.pages.length > 0);
  const idx = list.findIndex((c) => c.id === params.chapter);
  if (idx < 0) notFound();
  const pick = (c?: typeof list[number]) => (c ? { id: c.id, title: c.title } : null);
  return (
    <Player courseId={meta.id} courseTitle={`${meta.app}アプリ ${meta.title}`} chapter={list[idx]} chapterNo={idx + 1}
      chapterCount={list.length} next={pick(list[idx + 1])} prev={pick(list[idx - 1])} />
  );
}
