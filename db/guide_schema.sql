-- 操作ガイド(guide.on-s.co.jp)用。新しい Supabase プロジェクトの SQL Editor で1回だけ実行する
-- 学習者(管理画面で登録する人)。見られるコースと、入れる期限を持つ
create table if not exists public.guide_learners (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  email text not null unique,
  courses text[] not null default '{}',
  access_days integer null check (access_days is null or (access_days between 1 and 3650)),  -- null = 期限なし
  access_until timestamptz null,                                                             -- リンクを発行した時点から access_days 日。null = 期限なし
  link_issued_at timestamptz null,
  auth_user_id uuid null,                                                                    -- ログイン用ユーザー(削除のときに一緒に消す)
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- 読み書きはサーバーの API(service role)だけで行う。ブラウザ(anon / authenticated)からは一切触らせない
alter table public.guide_learners enable row level security;
-- ポリシーを作らない = anon / authenticated は読めない・書けない
