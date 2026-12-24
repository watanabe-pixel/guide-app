// コース(学習権限の単位)の一覧。管理画面で人ごとに付けるのはこの id
//   device: 'mobile' はスマホ前提 / 'pc' はPC画面前提(経費アプリの承認者4コース)
import fs from 'fs';
import path from 'path';

// source と pick があるコースは「絞ったコース」: source のコースから pick の章だけを、この順で見せる(画像は source のものを使う)
//   社員番号がまだ無い人(管理者が発行したリンクで入る人)が最初に覚える分。管理画面でコースとして付ける。勤怠から入った人には自動では付かない
export type CourseMeta = { id: string; app: '勤怠' | '経費'; title: string; device: 'mobile' | 'pc'; source?: string; pick?: string[] };

export const COURSES: CourseMeta[] = [
  // ★2026-12-24: 社員番号がまだ無い人向け(全社員のメールのみの人 / 現場社員のメールのみの人。内勤は絞らない)。管理画面・一覧で一番上に出すため先頭に置く
  { id: 'first_kintai', app: '勤怠', title: '最初に覚える勤怠', device: 'mobile', source: 'kintai_employee',
    pick: ['k-emp-03', 'k-emp-04', 'k-emp-05', 'k-emp-06', 'k-emp-07', 'k-emp-08', 'k-emp-09', 'k-emp-10', 'k-emp-18'] },
  { id: 'first_genba', app: '経費', title: '最初に覚える経費', device: 'mobile', source: 'ringi_genba',
    pick: ['g-portal', 'g-new', 'g-commute', 'g-receipt', 'g-guide', 'g-trip'] },
  { id: 'kintai_employee', app: '勤怠', title: '社員勤怠', device: 'mobile' },
  { id: 'kintai_approver', app: '勤怠', title: '客先承認者', device: 'mobile' },
  { id: 'kintai_emp_approver', app: '勤怠', title: '社員兼承認者', device: 'mobile' },
  { id: 'ringi_genba', app: '経費', title: '現場社員経費', device: 'mobile' },
  { id: 'ringi_kobarai', app: '経費', title: '内勤 小払い', device: 'mobile' },
  { id: 'ringi_commute', app: '経費', title: '内勤 通勤費', device: 'mobile' },
  { id: 'ringi_ringi', app: '経費', title: '内勤 稟議', device: 'mobile' },
  { id: 'ringi_genba_approver', app: '経費', title: '現場経費承認者', device: 'pc' },
  { id: 'ringi_kobarai_approver', app: '経費', title: '内勤 小払い承認者', device: 'pc' },
  { id: 'ringi_commute_approver', app: '経費', title: '内勤 通勤費承認者', device: 'pc' },
  { id: 'ringi_ringi_approver', app: '経費', title: '内勤 稟議承認者', device: 'pc' },
];
export const COURSE_IDS = COURSES.map((c) => c.id);
export const courseMeta = (id: string) => COURSES.find((c) => c.id === id) || null;

export type Box = { x: number; y: number; w: number; h: number; tag: string; type: string; options?: { value: string; label: string }[];
  style?: { color?: string; fontSize?: string; fontWeight?: string; paddingLeft?: string; textAlign?: string; background?: string; radius?: string } };
export type Target = { type: 'fill' | 'select' | 'click' | 'check'; value?: string; label?: string; box: Box; dialogs?: { type: string; message: string }[] };
export type GuidePage = { image: string; width: number; height: number; say: string; note?: string; targets: Target[] };
export type Chapter = { id: string; title: string; keywords: string[]; intro?: string; device: 'mobile' | 'pc'; pages: GuidePage[];
  final: { image: string; width: number; height: number; say: string } };
export type CourseContent = { id: string; app: string; title: string; device: string; chapters: Chapter[] };

const CONTENT_DIR = path.join(process.cwd(), 'content');

export function loadCourse(id: string): CourseContent | null {
  const meta = courseMeta(id);
  if (!meta) return null;
  const p = path.join(CONTENT_DIR, `${meta.source || id}.json`);
  if (!fs.existsSync(p)) return null;
  const c: CourseContent = JSON.parse(fs.readFileSync(p, 'utf8'));
  if (!meta.source || !meta.pick) return c;
  // 絞ったコース: pick の章だけ、pick の順で(見つからない章は飛ばす)
  const chapters = meta.pick.map((cid) => c.chapters.find((ch) => ch.id === cid)).filter((ch): ch is Chapter => !!ch);
  return { ...c, id: meta.id, title: meta.title, chapters };
}

// 画像の置き場所のコース(絞ったコースは元のコース)
export const imageCourseDir = (id: string) => courseMeta(id)?.source || id;

// 一覧と検索に使う軽い形(画像や当たり枠は持たない)
export type ChapterSummary = { course: string; id: string; no: number; title: string; keywords: string[] };
export function summaries(courseIds: string[]): { course: CourseMeta; chapters: ChapterSummary[] }[] {
  return COURSES.filter((c) => courseIds.includes(c.id)).map((c) => {
    const content = loadCourse(c.id);
    const chapters = (content?.chapters || []).filter((ch) => ch.pages && ch.pages.length > 0)
      .map((ch, i) => ({ course: c.id, id: ch.id, no: i + 1, title: ch.title, keywords: ch.keywords || [] }));
    return { course: c, chapters };
  });
}
