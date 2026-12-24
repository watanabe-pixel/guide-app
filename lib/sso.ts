// 勤怠アプリ(kintai.on-s.co.jp)からの「署名付きの合図」を確かめ、見せるコースを決める(2026-12-23)
//   合図を作る側: kintai-app の app/api/guide_sso/route.ts。署名の鍵は両方の GUIDE_SSO_SECRET(同じ値)
//   合図の形: <本文(base64url の JSON)>.<署名(base64url の HMAC-SHA256)>
import { createHmac, timingSafeEqual, createHash } from 'crypto';

export type SsoClaims = {
  v: number; id: string; name: string; role: string; wt: string;
  ka: boolean; ag: boolean; an: boolean; ac: boolean; kx: boolean;
  iat: number; exp: number; jti: string;
};

const SKEW = 30; // 勤怠とガイドの時計のずれを 30 秒まで許す

const fromB64url = (s: string) => Buffer.from(s.replace(/-/g, '+').replace(/_/g, '/'), 'base64');

// 戻り値: { ok: true, claims } か { ok: false, reason }。reason は画面の出し分けに使う
export function verifySsoToken(token: string, secret: string, nowSec = Math.floor(Date.now() / 1000)):
  { ok: true; claims: SsoClaims } | { ok: false; reason: 'config' | 'format' | 'signature' | 'expired' } {
  if (!secret || secret.length < 32) return { ok: false, reason: 'config' };
  const m = /^([A-Za-z0-9_-]+)\.([A-Za-z0-9_-]+)$/.exec(token || '');
  if (!m) return { ok: false, reason: 'format' };
  const want = createHmac('sha256', secret).update(m[1]).digest();
  const got = fromB64url(m[2]);
  if (got.length !== want.length || !timingSafeEqual(got, want)) return { ok: false, reason: 'signature' };
  let c: SsoClaims;
  try { c = JSON.parse(fromB64url(m[1]).toString('utf8')); } catch { return { ok: false, reason: 'format' }; }
  if (!c || c.v !== 1 || typeof c.id !== 'string' || !c.id || typeof c.jti !== 'string' || !c.jti || typeof c.exp !== 'number' || typeof c.iat !== 'number') return { ok: false, reason: 'format' };
  if (c.exp + SKEW < nowSec || c.iat - SKEW > nowSec || c.exp - c.iat > 600) return { ok: false, reason: 'expired' };
  return { ok: true, claims: c };
}

// 勤怠の属性 → 見せるコース(勤怠の画面・経費の画面で、その人に出るメニューに合わせる)
//   admin(勤怠管理者)      : 全コース
//   approver(客先承認者)    : 勤怠「客先承認者」
//   employee / employee_approver: 勤怠「社員」/「社員兼承認者」(勤怠対象外 kintai_excluded の人は勤怠なし)
//                                 経費は 外勤 → 現場社員経費 / 内勤 → 小払い・稟議・通勤費(通勤費は経費管理者に出さない。ポータルの showCommute と同じ)
//   経費の承認権限: can_approve_genba → 現場経費承認者 / can_approve_naikin → 小払い承認者・稟議承認者 / can_approve_commute → 通勤費承認者
//   経費管理者(is_keihi_admin): 承認者コース4つ
//   sales(営業)              : なし(勤怠側で合図を作らない)
export const ALL_COURSES = [
  'kintai_employee', 'kintai_approver', 'kintai_emp_approver',
  'ringi_genba', 'ringi_kobarai', 'ringi_commute', 'ringi_ringi',
  'ringi_genba_approver', 'ringi_kobarai_approver', 'ringi_commute_approver', 'ringi_ringi_approver',
];
export function coursesFor(c: Pick<SsoClaims, 'role' | 'wt' | 'ka' | 'ag' | 'an' | 'ac' | 'kx'>): string[] {
  if (c.role === 'admin') return [...ALL_COURSES];
  const s = new Set<string>();
  const isEmp = c.role === 'employee' || c.role === 'employee_approver';
  if (c.role === 'approver') s.add('kintai_approver');
  if (isEmp && !c.kx) s.add(c.role === 'employee' ? 'kintai_employee' : 'kintai_emp_approver');
  if (isEmp && c.wt === '外勤') s.add('ringi_genba');
  if (isEmp && c.wt === '内勤') { s.add('ringi_kobarai'); s.add('ringi_ringi'); if (!c.ka) s.add('ringi_commute'); }
  if (c.ag || c.ka) s.add('ringi_genba_approver');
  if (c.an || c.ka) { s.add('ringi_kobarai_approver'); s.add('ringi_ringi_approver'); }
  if (c.ac || c.ka) s.add('ringi_commute_approver');
  return ALL_COURSES.filter((x) => s.has(x));
}

// 勤怠から入った人のログイン用メールアドレス(本物のメールではない。届かない宛先で、ログインの名札にだけ使う)
export function ssoEmail(employeeId: string) {
  return `sso-${createHash('sha256').update(employeeId).digest('hex').slice(0, 20)}@sso.guide.on-s.co.jp`;
}

// 管理画面を使える人(経費管理者 is_keihi_admin か 現場経費承認者 can_approve_genba)
export function isGuideAdmin(c: Pick<SsoClaims, 'role' | 'ka' | 'ag'>) {
  return c.ka === true || c.ag === true;
}

export const SSO_DAYS = 30; // 勤怠から最後に入った日から、この日数だけ自動のコースを見られる(退職して勤怠に入れなくなると自然に切れる)
