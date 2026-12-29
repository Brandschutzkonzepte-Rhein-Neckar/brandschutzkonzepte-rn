#!/bin/bash
# Vorher setzen: TEST_JWT (beliebig, mind. 32 Zeichen, nur lokal); daraus den anon-Schlüssel nach anon.txt
# Isolierte Supabase-Testumgebung: PostgreSQL 17 + PostgREST + Supabase Auth (GoTrue) + Gateway. Nur localhost.
cd /tmp/sbt; N=$PWD/node_modules/@embedded-postgres/linux-x64/native; S=lokales-testgeheimnis-mindestens-32-zeichen-lang
id pgt >/dev/null 2>&1 || useradd -m pgt; chmod -R a+rX /tmp/sbt; chmod a+x $N/bin/*
# Symlinks der Bibliotheken herstellen (npm liefert sie als Liste)
python3 - <<P
import json,os
b='$PWD/node_modules/@embedded-postgres/linux-x64/';f=b+'native/pg-symlinks.json'
if os.path.exists(f):
  for l in json.load(open(f)):
    t=b+l['target']
    if not os.path.lexists(t): os.symlink(os.path.relpath(b+l['source'],os.path.dirname(t)),t)
P
export LD_LIBRARY_PATH=$N/lib
if [ ! -d /home/pgt/data ]; then su pgt -c "LD_LIBRARY_PATH=$N/lib $N/bin/initdb -D /home/pgt/data -U postgres -A trust -E UTF8 --locale=C.UTF-8" >/tmp/sbt/initdb.log 2>&1; fi
su pgt -c "LD_LIBRARY_PATH=$N/lib $N/bin/pg_ctl -D /home/pgt/data -o '-p 55432 -c listen_addresses=127.0.0.1 -c unix_socket_directories=/tmp' -l /home/pgt/pg.log -w start" >/dev/null
P="psql -q -h 127.0.0.1 -p 55432 -U postgres -v ON_ERROR_STOP=1"
if ! $P -tAc "select 1 from pg_roles where rolname='authenticator'" | grep -q 1; then $P -f roles.sql; fi
export GOTRUE_DB_DRIVER=postgres DATABASE_URL="postgres://supabase_auth_admin@127.0.0.1:55432/postgres?sslmode=disable&search_path=auth" GOTRUE_DB_NAMESPACE=auth API_EXTERNAL_URL=http://localhost:54321/auth/v1 GOTRUE_SITE_URL=http://localhost:8796 GOTRUE_JWT_SECRET=$S GOTRUE_JWT_EXP=3600 GOTRUE_JWT_AUD=authenticated GOTRUE_JWT_DEFAULT_GROUP_NAME=authenticated GOTRUE_JWT_ADMIN_ROLES=service_role GOTRUE_API_HOST=127.0.0.1 PORT=9999 GOTRUE_MAILER_AUTOCONFIRM=true GOTRUE_EXTERNAL_EMAIL_ENABLED=true GOTRUE_DISABLE_SIGNUP=false GOTRUE_LOG_LEVEL=error
B=$PWD/auth/gotrue; [ -x $B ] || B=$PWD/auth/auth
(cd auth && $B migrate >/tmp/sbt/auth_mig.log 2>&1; nohup $B serve >/tmp/sbt/auth.log 2>&1 &)
sleep 2
if [ "$($P -tAc "select to_regclass('public.docs')")" = "" ]; then $P -f schema.sql; fi
PGRST_DB_URI="postgres://authenticator@127.0.0.1:55432/postgres" PGRST_DB_SCHEMAS=public PGRST_DB_ANON_ROLE=anon PGRST_JWT_SECRET=$S PGRST_SERVER_PORT=3001 PGRST_SERVER_HOST=127.0.0.1 PGRST_DB_MAX_ROWS=1000 nohup bin/postgrest >/tmp/sbt/rest.log 2>&1 &
sleep 1; JS=$S nohup node gw.js >/tmp/sbt/gw.log 2>&1 &
sleep 2; curl -s localhost:54321/auth/v1/health; echo; $P -tAc 'select version()' | cut -c1-20
