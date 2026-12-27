-- 编程冒险岛 Supabase 初始化 SQL（在 Dashboard -> SQL Editor 执行）
create table if not exists public.player_saves (
 user_id uuid primary key references auth.users(id) on delete cascade,
 save_data jsonb not null default '{}'::jsonb,
 updated_at timestamptz not null default now()
);
create table if not exists public.leaderboard (
 user_id uuid primary key references auth.users(id) on delete cascade,
 nickname text not null default '岛屿旅人',
 level integer not null default 1,
 score integer not null default 0,
 updated_at timestamptz not null default now()
);
create table if not exists public.pvp_rooms (
 id uuid primary key default gen_random_uuid(),
 host_id uuid not null references auth.users(id) on delete cascade,
 guest_id uuid references auth.users(id) on delete set null,
 status text not null default 'waiting' check(status in ('waiting','playing','finished','cancelled')),
 result jsonb not null default '{}'::jsonb,
 created_at timestamptz not null default now()
);
alter table public.player_saves enable row level security;
alter table public.leaderboard enable row level security;
alter table public.pvp_rooms enable row level security;
drop policy if exists "save owner select" on public.player_saves;
create policy "save owner select" on public.player_saves for select to authenticated using(auth.uid()=user_id);
drop policy if exists "save owner insert" on public.player_saves;
create policy "save owner insert" on public.player_saves for insert to authenticated with check(auth.uid()=user_id);
drop policy if exists "save owner update" on public.player_saves;
create policy "save owner update" on public.player_saves for update to authenticated using(auth.uid()=user_id) with check(auth.uid()=user_id);
drop policy if exists "leaderboard public read" on public.leaderboard;
create policy "leaderboard public read" on public.leaderboard for select to anon,authenticated using(true);
drop policy if exists "leaderboard owner insert" on public.leaderboard;
create policy "leaderboard owner insert" on public.leaderboard for insert to authenticated with check(auth.uid()=user_id);
drop policy if exists "leaderboard owner update" on public.leaderboard;
create policy "leaderboard owner update" on public.leaderboard for update to authenticated using(auth.uid()=user_id) with check(auth.uid()=user_id);
drop policy if exists "room participant read" on public.pvp_rooms;
create policy "room participant read" on public.pvp_rooms for select to authenticated using(auth.uid()=host_id or auth.uid()=guest_id or status='waiting');
drop policy if exists "room owner create" on public.pvp_rooms;
create policy "room owner create" on public.pvp_rooms for insert to authenticated with check(auth.uid()=host_id);
drop policy if exists "room participant update" on public.pvp_rooms;
create policy "room participant update" on public.pvp_rooms for update to authenticated using(auth.uid()=host_id or auth.uid()=guest_id) with check(auth.uid()=host_id or auth.uid()=guest_id);
alter publication supabase_realtime add table public.pvp_rooms;
