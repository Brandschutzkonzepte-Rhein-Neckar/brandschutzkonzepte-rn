-- Holt EINE Zeichnung mit allen Formen aus der letzten Sicherung zurück. Vorher alle Dashboard-Fenster schließen.
-- PLAN-ID unten eintragen. Der aktuelle Stand wird vorher ebenfalls gesichert, der Schritt ist also umkehrbar.
begin;
do $$
declare p text := 'HIER-PLAN-ID'; quelle bigint; neu bigint; n int;
begin
 select max(s.lauf) into quelle from sicherung.docs s join sicherung.lauf l on l.id=s.lauf where s.col in('plaene','plaene2') and s.id=p and l.anlass not like 'vor Wiederherstellung%';
 if quelle is null then raise exception 'Zeichnung % ist in keiner Sicherung enthalten', p; end if;
 insert into sicherung.lauf(anlass) values('vor Wiederherstellung '||p) returning id into neu;
 insert into sicherung.docs select neu,col,id,data,updated_at,updated_by::text from public.docs where (col in('plaene','plaene2') and id=p) or (col in('formen','formen2') and data->>'pl'=p);
 get diagnostics n=row_count; update sicherung.lauf set zeilen=n where id=neu;
 delete from public.docs where (col in('plaene','plaene2') and id=p) or (col in('formen','formen2') and data->>'pl'=p);
 insert into public.docs(col,id,data,updated_at) select col,id,data,now() from sicherung.docs
  where lauf=quelle and ((col in('plaene','plaene2') and id=p) or (col in('formen','formen2') and data->>'pl'=p))
  on conflict(col,id) do update set data=excluded.data,updated_at=excluded.updated_at;
end $$;
commit;
