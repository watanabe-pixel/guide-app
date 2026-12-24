// 教材の画像。ログインしていて、そのコースの権限がある人にだけ返す
import fs from 'fs';
import path from 'path';
import { NextResponse } from 'next/server';
import { currentAccess } from '@/lib/access';
import { imageCourseDir } from '@/lib/courses';

export const dynamic = 'force-dynamic';

export async function GET(_req: Request, { params }: { params: { path: string[] } }) {
  const [course, chapter, file] = params.path || [];
  if (!course || !chapter || !file || params.path.length !== 3 || !/^[\w-]+$/.test(course) || !/^[\w-]+$/.test(chapter) || !/^\d+\.webp$/.test(file)) {
    return new NextResponse('not found', { status: 404 });
  }
  const acc = await currentAccess();
  if (!acc.courses.includes(course)) return new NextResponse('forbidden', { status: 403 });
  const p = path.join(process.cwd(), 'content', imageCourseDir(course), chapter, file); // 絞ったコースは元のコースの画像
  if (!fs.existsSync(p)) return new NextResponse('not found', { status: 404 });
  return new NextResponse(fs.readFileSync(p), { headers: { 'Content-Type': 'image/webp', 'Cache-Control': 'private, max-age=86400' } });
}
