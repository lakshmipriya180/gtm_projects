create table public.experiment_exposures (
  experiment text not null check (experiment ~ '^[a-z0-9_]{2,40}$'),
  visitor_id text not null check (length(visitor_id) between 8 and 40),
  variant text not null check (variant in ('A','B')),
  first_seen_at timestamptz not null default now(),
  primary key (experiment, visitor_id)                 -- one exposure per visitor
);
alter table public.experiment_exposures enable row level security;
create policy experiment_exposures_admin_select on public.experiment_exposures for select using (public.is_crm_admin());

create function public.record_exposure(p_experiment text, p_visitor text, p_variant text)
returns void language plpgsql security definer set search_path to '' as $$
begin
  if p_experiment is distinct from 'join_headline' or p_variant not in ('A','B') or p_visitor !~ '^[A-Za-z0-9-]{8,40}$' then return; end if;
  insert into public.experiment_exposures (experiment, visitor_id, variant) values (p_experiment, p_visitor, p_variant)
  on conflict (experiment, visitor_id) do nothing;
end $$;

create view public.experiment_join_headline with (security_invoker = true) as
with cfg as (select (value->'join_headline'->>'started_at')::timestamptz as started_at from public.funnel_settings where key = 'experiments'),
exp as (select variant, count(*) as visitors from public.experiment_exposures, cfg
        where experiment = 'join_headline' and first_seen_at >= cfg.started_at group by variant),
su as (select a.detail->>'variant' as variant, a.contact_id
       from public.contact_activities a, cfg
       where a.type = 'waitlist_joined' and a.created_at >= cfg.started_at
         and a.detail->>'variant' in ('A','B') and coalesce(a.detail->>'repeat', 'false') <> 'true'
       group by 1, 2)
select v.variant, coalesce(e.visitors, 0) as visitors, count(su.contact_id) as signups,
       count(su.contact_id) filter (where c.email_confirmed_at is not null) as confirmed,
       count(su.contact_id) filter (where c.survey_completed_at is not null) as surveyed
from (values ('A'), ('B')) v(variant)
left join exp e on e.variant = v.variant
left join su on su.variant = v.variant
left join public.contacts c on c.id = su.contact_id
group by v.variant, e.visitors;
