-- One row per person on the waitlist.
create view public.waitlist_people with (security_invoker = true) as
select c.id as contact_id, c.created_at as signed_up_at, c.original_source as source,
       nullif(c.first_utm->>'utm_campaign', '') as campaign, nullif(c.first_utm->>'utm_medium', '') as medium,
       c.ab_variant as variant, (c.original_source = 'legacy_website_waitlist') as is_legacy,
       c.email_confirmed_at, c.survey_completed_at, coalesce(c.beta_status, 'none') as beta_status, c.beta_interest,
       (c.consent_status = 'unsubscribed') as unsubscribed,
       (c.email_confirmed_at is not null) as confirmed,
       (c.survey_completed_at is not null) as surveyed,
       (coalesce(c.beta_status, 'none') in ('candidate','invited','accepted','onboarded')) as candidate,
       (coalesce(c.beta_status, 'none') in ('invited','accepted','onboarded')) as invited,
       (coalesce(c.beta_status, 'none') in ('accepted','onboarded')) as accepted,
       (coalesce(c.beta_status, 'none') = 'onboarded') as onboarded
from public.contacts c
where 'waitlist' = any(coalesce(c.tags, '{}')) or c.original_source = 'legacy_website_waitlist'
   or exists (select 1 from public.contact_activities a where a.contact_id = c.id and a.type = 'waitlist_joined');

-- The funnel, each person counted once at the furthest step reached.
create view public.waitlist_funnel with (security_invoker = true) as
select count(*) as signed_up, count(*) filter (where confirmed) as confirmed, count(*) filter (where surveyed) as survey_completed,
       count(*) filter (where candidate) as beta_candidates, count(*) filter (where invited) as beta_invited,
       count(*) filter (where accepted) as beta_accepted, count(*) filter (where onboarded) as beta_onboarded,
       count(*) filter (where unsubscribed) as unsubscribed
from public.waitlist_people;

-- The same funnel by dimension.
create view public.waitlist_funnel_by with (security_invoker = true) as
with p as (
  select 'source'::text as dimension, coalesce(source, '(none)') as value, * from public.waitlist_people
  union all select 'campaign', coalesce(campaign, '(none)'), * from public.waitlist_people
  union all select 'variant', coalesce(variant, '(not recorded)'), * from public.waitlist_people
  union all select 'signup_month', to_char(signed_up_at at time zone 'UTC', 'YYYY-MM'), * from public.waitlist_people
  union all select 'cohort', case when is_legacy then 'original waitlist' else 'new signups' end, * from public.waitlist_people
)
select dimension, value, count(*) as signed_up, count(*) filter (where confirmed) as confirmed,
       count(*) filter (where surveyed) as survey_completed, count(*) filter (where candidate) as beta_candidates,
       count(*) filter (where invited) as beta_invited, count(*) filter (where accepted) as beta_accepted,
       count(*) filter (where onboarded) as beta_onboarded
from p group by dimension, value;

-- Survey answers as counts only.
create view public.waitlist_insights with (security_invoker = true) as
select 'pain_point'::text as kind, lower(btrim(biggest_challenge)) as value, count(*) as people
  from public.waitlist_survey_responses where nullif(btrim(biggest_challenge), '') is not null group by 1, 2
union all select 'feature', f, count(*) from public.waitlist_survey_responses s, unnest(s.features_interest) f group by 1, 2
union all select 'family_structure', lower(btrim(family_structure)), count(*)
  from public.waitlist_survey_responses where nullif(btrim(family_structure), '') is not null group by 1, 2;

-- People stuck between steps.
create view public.waitlist_stuck with (security_invoker = true) as
select 'Signed up, not confirmed after 3+ days' as label, count(*) as people
  from public.waitlist_people where not confirmed and not unsubscribed and signed_up_at < now() - interval '3 days'
union all select 'Confirmed, no survey after 3+ days', count(*)
  from public.waitlist_people where confirmed and not surveyed and not unsubscribed and email_confirmed_at < now() - interval '3 days'
union all select 'Beta candidate, not yet invited', count(*) from public.waitlist_people where candidate and not invited;

revoke all on public.waitlist_people, public.waitlist_funnel, public.waitlist_funnel_by, public.waitlist_insights, public.waitlist_stuck from anon, public;
