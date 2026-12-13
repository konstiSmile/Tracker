-- Tracker – Stimmungs-Erinnerungen (4.31). Nur neue Teile, nichts Bestehendes wird geändert.
-- Pro Push-Abo (tracker_push.endpoint) an/aus. Jeden Tag zwei Zufallszeiten: 11:00–13:00 und 16:00–18:00 (Europe/Berlin).
-- Gesendet wird nur, wenn in den 150 Minuten davor keine Stimmung eingetragen wurde (laut Sync-Daten in tracker_days).

create table if not exists public.tracker_push_mood (
  endpoint text primary key,
  code_hash text not null,
  d date,
  r1 time,
  r2 time,
  s1 date,
  s2 date,
  updated_at timestamptz not null default now()
);
alter table public.tracker_push_mood enable row level security;

-- App: an (p_on = true) oder aus
create or replace function public.tr_push_mood(p_code text, p_endpoint text, p_on boolean)
returns jsonb language plpgsql security definer set search_path = public as $$
declare h text;
begin
  if p_code is null or length(p_code) < 16 then raise exception 'code too short'; end if;
  h := encode(sha256(convert_to(p_code,'UTF8')),'hex');
  if not exists (select 1 from tracker_push where endpoint = p_endpoint and code_hash = h) then raise exception 'no subscription'; end if;
  if p_on then
    insert into tracker_push_mood(endpoint, code_hash) values (p_endpoint, h)
    on conflict (endpoint) do update set code_hash = excluded.code_hash, updated_at = now();
  else
    delete from tracker_push_mood where endpoint = p_endpoint and code_hash = h;
  end if;
  return jsonb_build_object('ok', true, 'on', p_on);
end $$;

-- Nur Edge Function: wer bekommt jetzt eine Stimmungs-Erinnerung? Markiert als erledigt (kein Doppelversand).
-- Fenster 1 Stunde nach der Zufallszeit (Aufruf alle 15 Minuten).
create or replace function public.tr_push_mood_due()
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  loc timestamp := now() at time zone 'Europe/Berlin'; ld date := loc::date; lt time := loc::time; x jsonb;
begin
  -- abgemeldete Abos aufräumen, neue Zufallszeiten für heute
  delete from tracker_push_mood m where not exists (select 1 from tracker_push p where p.endpoint = m.endpoint);
  update tracker_push_mood set d = ld,
    r1 = time '11:00' + floor(random() * 120) * interval '1 minute',
    r2 = time '16:00' + floor(random() * 120) * interval '1 minute'
    where d is distinct from ld;
  with due as (
    update tracker_push_mood set
      s1 = case when s1 is distinct from ld and lt >= r1 and lt < r1 + interval '1 hour' then ld else s1 end,
      s2 = case when s2 is distinct from ld and lt >= r2 and lt < r2 + interval '1 hour' then ld else s2 end
    where (s1 is distinct from ld and lt >= r1 and lt < r1 + interval '1 hour')
       or (s2 is distinct from ld and lt >= r2 and lt < r2 + interval '1 hour')
    returning endpoint, code_hash)
  select coalesce(jsonb_agg(jsonb_build_object('endpoint', p.endpoint, 'p256dh', p.p256dh, 'auth', p.auth, 'kind', 'mood')), '[]') into x
    from due join tracker_push p on p.endpoint = due.endpoint
    where not exists (
      select 1 from tracker_days t, jsonb_array_elements(coalesce(t.data->'mood'->'log', '[]'::jsonb)) e
      where t.code_hash = due.code_hash and t.d = ld and not t.deleted
        and coalesce(e->>'t', '') ~ '^\d{2}:\d{2}$' and (e->>'t')::time > lt - interval '150 minutes');
  return x;
end $$;

revoke all on function public.tr_push_mood(text, text, boolean), public.tr_push_mood_due() from public, anon, authenticated;
grant execute on function public.tr_push_mood(text, text, boolean) to anon;
grant execute on function public.tr_push_mood_due() to service_role;
