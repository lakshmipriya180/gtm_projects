-- Lifecycle send log and claim function (Postgres / Supabase). Excerpt of the production migration.
create table public.lifecycle_sends (
  id uuid primary key default gen_random_uuid(),
  contact_id uuid not null references public.contacts(id) on delete cascade,
  email_key text not null check (email_key in ('repermission','survey_reminder','re_engagement','beta_invitation')),
  status text not null default 'claimed' check (status in ('claimed','sent','failed','skipped')),
  detail text,
  created_at timestamptz not null default now(),
  sent_at timestamptz,
  unique (contact_id, email_key)               -- the database, not the code, guarantees "once per person"
);
alter table public.lifecycle_sends enable row level security;
create policy lifecycle_sends_admin_select on public.lifecycle_sends for select using (public.is_crm_admin());

-- Who may get the one-time re-permission email.
create function fhq_private.repermission_eligible(p_contact public.contacts)
returns boolean language sql stable security definer set search_path to '' as $$
  select p_contact.original_source = 'legacy_website_waitlist'
    and p_contact.email_confirmed_at is null
    and p_contact.consent_status = 'granted'
    and not ('email_needs_review' = any(coalesce(p_contact.tags, '{}')))
    and not exists (select 1 from public.applications ap where ap.contact_id = p_contact.id)
    and not exists (select 1 from public.crm_admins a join auth.users u on u.id = a.user_id where lower(u.email) = p_contact.email)
$$;

-- Claims what is due. Callers must hold the server key; the switches live in funnel_settings('lifecycle').
create function public.lifecycle_claim_due(p_token text, p_limit integer default 50)
returns jsonb language plpgsql security definer set search_path to '' as $function$
declare cfg jsonb; v_out jsonb; v_daily int; v_today int; v_note text;
begin
  if not fhq_private.journey_token_ok(p_token) then raise exception 'not allowed'; end if;
  select value into cfg from public.funnel_settings where key = 'lifecycle';
  if cfg is null then return '[]'::jsonb; end if;
  v_note := btrim(coalesce(cfg->>'progress_note', ''));
  v_daily := greatest(0, least(coalesce((cfg->'repermission'->>'daily')::int, 20), 100));
  select count(*) into v_today from public.lifecycle_sends where email_key = 'repermission' and created_at > now() - interval '24 hours';

  with cand as (
    select c.id as contact_id, 'survey_reminder'::text as email_key, 1 as prio from public.contacts c
    where coalesce((cfg->>'survey_reminder')::boolean, false)
      and c.email_confirmed_at <= now() - interval '3 days' and c.survey_completed_at is null
    union all
    select c.id, 're_engagement', 2 from public.contacts c
    where coalesce((cfg->>'re_engagement')::boolean, false) and v_note <> ''
      and c.email_confirmed_at is not null
      and coalesce(c.survey_completed_at, c.email_confirmed_at) <= now() - interval '45 days'
      and coalesce(c.beta_status, 'none') in ('none', 'candidate')
    union all
    select c.id, 'repermission', 3 from public.contacts c
    where coalesce((cfg->'repermission'->>'active')::boolean, false) and fhq_private.repermission_eligible(c)
  ),
  eligible as (
    select cd.*, c.email, c.first_name, c.created_at as signed_up_at,
           row_number() over (partition by cd.email_key order by c.created_at) as rn
    from cand cd join public.contacts c on c.id = cd.contact_id
    where c.consent_status = 'granted'
      and not exists (select 1 from public.lifecycle_sends ls where ls.contact_id = cd.contact_id and ls.email_key = cd.email_key)
      and not exists (select 1 from public.lifecycle_sends ls where ls.contact_id = cd.contact_id and ls.created_at > now() - interval '20 hours')
      and not exists (select 1 from public.journey_sends js where js.contact_id = cd.contact_id and js.created_at > now() - interval '20 hours')
  ),
  pick as (
    select distinct on (contact_id) * from eligible
    where email_key <> 'repermission' or rn <= greatest(0, v_daily - v_today)     -- 20-a-day cap
    order by contact_id, prio limit greatest(1, least(p_limit, 200))
  ),
  claimed as (
    insert into public.lifecycle_sends (contact_id, email_key)
    select contact_id, email_key from pick on conflict (contact_id, email_key) do nothing
    returning id, contact_id, email_key
  )
  select coalesce(jsonb_agg(jsonb_build_object('id', cl.id, 'contact_id', cl.contact_id, 'key', cl.email_key,
           'email', p.email, 'first_name', p.first_name, 'signed_up_at', p.signed_up_at, 'progress_note', v_note)), '[]'::jsonb)
  into v_out from claimed cl join pick p on p.contact_id = cl.contact_id and p.email_key = cl.email_key;
  return v_out;
end $function$;

-- Tested inside a transaction that is rolled back: switches off -> 0 claimed; re-permission on -> exactly 20;
-- second call the same day -> 0; never the founder, flagged addresses or non-waitlist contacts.
