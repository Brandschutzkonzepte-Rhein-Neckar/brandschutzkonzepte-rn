-- Vergleicht die letzte Sicherung mit dem laufenden Bestand. Nur lesend. Direkt nach dem Sichern: alles "gleich".
with l as (select max(id) id from sicherung.lauf), s as (select * from sicherung.docs where lauf=(select id from l)),
 b as (select col,id,data from public.docs where col in('plaene','formen','plaene2','formen2','auftraege','pins','maengel','begehungen'))
select coalesce(s.col,b.col) col, count(*) filter(where s.data=b.data) gleich, count(*) filter(where s.data<>b.data) geaendert,
 count(*) filter(where b.id is null) inzwischen_geloescht, count(*) filter(where s.id is null) inzwischen_neu
from s full join b on b.col=s.col and b.id=s.id group by 1 order by 1;
