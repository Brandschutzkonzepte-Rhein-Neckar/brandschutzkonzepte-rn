create role anon nologin noinherit; create role authenticated nologin noinherit; create role service_role nologin noinherit bypassrls;
create role authenticator login noinherit; grant anon,authenticated,service_role to authenticator;
create role supabase_auth_admin login createrole noinherit; create schema auth authorization supabase_auth_admin; alter role supabase_auth_admin set search_path='auth';
grant usage on schema auth to anon,authenticated,service_role; alter role authenticator set statement_timeout='8s';
create schema storage; create table storage.buckets(id text primary key,name text,public boolean,file_size_limit bigint); create table storage.objects(id uuid primary key default gen_random_uuid(),bucket_id text,name text,metadata jsonb,created_at timestamptz default now()); alter table storage.objects enable row level security;
create publication supabase_realtime; grant all on schema public to supabase_auth_admin;
alter default privileges in schema public grant all on tables to anon,authenticated,service_role;
