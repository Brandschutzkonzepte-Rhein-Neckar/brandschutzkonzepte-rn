-- Sicherung der Zeichnungsdaten vor einer Veröffentlichung. Ausführen im SQL-Editor als postgres.
-- Schreibt NUR in das neue Schema "sicherung". Bestehende Tabellen und Rechte bleiben unverändert.
-- Das Schema ist nicht in der API freigegeben und hat keine Rechte für anon/authenticated/service_role.
begin;
create schema if not exists sicherung;
create table if not exists sicherung.lauf(id bigint generated always as identity primary key, zeit timestamptz not null default now(), anlass text not null, zeilen int, pruefsumme text);
create table if not exists sicherung.docs(lauf bigint not null references sicherung.lauf(id), col text not null, id text not null, data jsonb not null, updated_at timestamptz, updated_by text, primary key(lauf,col,id));
create table if not exists sicherung.dateien(lauf bigint not null references sicherung.lauf(id), name text not null, groesse bigint, typ text, etag text, geaendert timestamptz, benutzt_von text[], primary key(lauf,name));
alter table sicherung.lauf enable row level security;
alter table sicherung.docs enable row level security;
alter table sicherung.dateien enable row level security;
revoke all on schema sicherung from public, anon, authenticated, service_role;
revoke all on all tables in schema sicherung from public, anon, authenticated, service_role;
with l as (insert into sicherung.lauf(anlass) values('vor Veröffentlichung 1.2') returning id)
insert into sicherung.docs select l.id,d.col,d.id,d.data,d.updated_at,d.updated_by::text from public.docs d,l
 where d.col in('plaene','formen','plaene2','formen2','auftraege','pins','maengel','begehungen');
insert into sicherung.dateien
 select (select max(id) from sicherung.lauf),o.name,(o.metadata->>'size')::bigint,o.metadata->>'mimetype',trim(both '"' from o.metadata->>'eTag'),o.updated_at,
  (select array_agg(d.col||'/'||d.id order by d.col,d.id) from public.docs d where position(o.name in d.data::text)>0)
 from storage.objects o where o.bucket_id='dateien';
update sicherung.lauf l set zeilen=(select count(*) from sicherung.docs s where s.lauf=l.id),
 pruefsumme=(select md5(string_agg(s.col||'/'||s.id||'='||md5(s.data::text),',' order by s.col,s.id)) from sicherung.docs s where s.lauf=l.id)
 where l.id=(select max(id) from sicherung.lauf);
commit;
