-- 操作ガイド(guide.on-s.co.jp)用。新しい Supabase プロジェクトの SQL Editor で1回だけ実行する
-- 学習者。入り方は2つで、どちらも同じ1行にまとまる(社員番号 employee_id が同じなら同じ人)
--   ① 勤怠から入る(既存社員): auto_courses(勤怠の属性から自動)を sso_until まで見られる
--   ② 管理者が発行したリンクで入る(勤怠のアカウントがまだ無い新人など): courses を access_until まで見られる
--   courses は「管理者が付けたコース」。①の人にも追加で付けられる
create table if not exists public.guide_learners (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  email text not null unique,                                                                -- ログイン用。勤怠から入った人は届かない名札のアドレス(sso-…@sso.guide.on-s.co.jp)
  employee_id text null unique,                                                              -- 勤怠の社員番号(客先承認者はログインのメール)。管理者の登録では空でもよい
  source text not null default 'manual' check (source in ('manual', 'sso')),                 -- 最初にどちらで作られたか(表示用)
  courses text[] not null default '{}',                                                      -- 管理者が付けたコース
  auto_courses text[] not null default '{}',                                                 -- 勤怠から入ったときに自動で付くコース(入るたびに作り直す)
  access_days integer null check (access_days is null or (access_days between 1 and 3650)),  -- リンクで入れる日数。null = 期限なし
  access_until timestamptz null,                                                             -- リンクを発行した時点から access_days 日。null = 期限なし
  link_issued_at timestamptz null,
  sso_until timestamptz null,                                                                -- 勤怠から最後に入った時点 + 30 日
  last_sso_at timestamptz null,
  is_guide_admin boolean not null default false,                                             -- 管理画面を使えるか(勤怠の経費管理者・現場経費承認者。勤怠から入るたびに作り直す)
  auth_user_id uuid null,                                                                    -- ログイン用ユーザー(削除のときに一緒に消す)
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- 勤怠からの合図の使用済み記録(同じ合図を2回使わせない)。1日たったものは /sso が消す
create table if not exists public.guide_sso_used (
  jti text primary key,
  used_at timestamptz not null default now()
);

-- 読み書きはサーバーの API(service role)だけで行う。ブラウザ(anon / authenticated)からは一切触らせない
alter table public.guide_learners enable row level security;
alter table public.guide_sso_used enable row level security;
-- ポリシーを作らない = anon / authenticated は読めない・書けない
