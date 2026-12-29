
create or replace function auth.jwt() returns jsonb language sql stable as $$ select coalesce(nullif(current_setting('request.jwt.claim',true),''),nullif(current_setting('request.jwt.claims',true),''))::jsonb $$;
create or replace function auth.uid() returns uuid language sql stable as $$ select nullif(auth.jwt()->>'sub','')::uuid $$;
create table public.team_emails (email text primary key check (email = lower(email)), rolle text not null default 'mitglied' check (rolle in ('owner','mitglied')), created_at timestamptz not null default now());
alter table public.team_emails enable row level security;
create or replace function public.is_team() returns boolean language sql stable security definer set search_path = '' as $$ select exists(select 1 from public.team_emails t where t.email = lower(coalesce(auth.jwt()->>'email',''))) $$;
create or replace function public.is_owner() returns boolean language sql stable security definer set search_path = '' as $$ select exists(select 1 from public.team_emails t where t.email = lower(coalesce(auth.jwt()->>'email','')) and t.rolle='owner') $$;
revoke all on function public.is_team() from public, anon; revoke all on function public.is_owner() from public, anon;
grant execute on function public.is_team() to authenticated; grant execute on function public.is_owner() to authenticated;
create policy "team liest team_emails" on public.team_emails for select to authenticated using (public.is_team());
create policy "owner verwaltet team_emails" on public.team_emails for all to authenticated using (public.is_owner()) with check (public.is_owner());
create table public.docs (col text not null check (char_length(col) between 1 and 60), id text not null check (char_length(id) between 1 and 200), data jsonb not null default '{}'::jsonb, updated_at timestamptz not null default now(), updated_by uuid default auth.uid(), primary key (col, id));
alter table public.docs enable row level security;
create policy "team liest docs" on public.docs for select to authenticated using (public.is_team());
create policy "team schreibt docs" on public.docs for insert to authenticated with check (public.is_team());
create policy "team ändert docs" on public.docs for update to authenticated using (public.is_team()) with check (public.is_team());
create policy "team löscht docs" on public.docs for delete to authenticated using (public.is_team());
alter publication supabase_realtime add table public.docs;
insert into storage.buckets (id, name, public, file_size_limit) values ('dateien','dateien', false, 52428800);
insert into public.team_emails values ('test@example.invalid','owner');
-- nur Testumgebung: Ersatz für den Realtime-Dienst
create function public.tst_notify() returns trigger language plpgsql as $$ begin perform pg_notify('docs', coalesce(new.col,old.col)); return null; end $$;
create trigger tst_rt after insert or update or delete on public.docs for each row execute function public.tst_notify();
