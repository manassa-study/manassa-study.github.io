-- Admin student dashboard: narrow client grants, trustworthy activity, and a
-- minimal admin-only summary. This migration deliberately does not backfill
-- last_activity_at from the legacy client-writable last_seen column.
ALTER TABLE public.profiles
  ADD COLUMN IF NOT EXISTS last_activity_at timestamptz;

ALTER TABLE public.admins
  ADD COLUMN IF NOT EXISTS user_id uuid REFERENCES auth.users(id) ON DELETE CASCADE;

-- Bind existing administrator emails to stable auth user IDs. If duplicate
-- email spellings point to one account, bind only one row; the confirmed-email
-- fallback below keeps the remaining legacy row working without public access.
WITH matches AS (
  SELECT a.ctid, u.id,
         pg_catalog.row_number() OVER (PARTITION BY u.id ORDER BY a.email) AS rn
    FROM public.admins AS a
    JOIN auth.users AS u
      ON pg_catalog.lower(u.email) = pg_catalog.lower(a.email)
     AND u.email_confirmed_at IS NOT NULL
)
UPDATE public.admins AS a
   SET user_id = m.id
  FROM matches AS m
 WHERE a.ctid = m.ctid AND m.rn = 1 AND a.user_id IS NULL;

CREATE UNIQUE INDEX IF NOT EXISTS admins_user_id_unique
  ON public.admins(user_id) WHERE user_id IS NOT NULL;

CREATE OR REPLACE FUNCTION private.is_admin()
RETURNS boolean
LANGUAGE sql
STABLE
SECURITY DEFINER
SET search_path = pg_catalog, public
AS $function$
  SELECT auth.uid() IS NOT NULL AND EXISTS (
    SELECT 1
      FROM public.admins AS a
     WHERE a.user_id = auth.uid()
        OR (
          a.user_id IS NULL
          AND pg_catalog.lower(a.email) = pg_catalog.lower(auth.jwt() ->> 'email')
          AND EXISTS (
            SELECT 1 FROM auth.users AS u
             WHERE u.id = auth.uid()
               AND u.email_confirmed_at IS NOT NULL
               AND pg_catalog.lower(u.email) = pg_catalog.lower(a.email)
          )
        )
  );
$function$;

-- Keep the legacy public helper aligned with the private authorization source.
CREATE OR REPLACE FUNCTION public.is_admin()
RETURNS boolean
LANGUAGE sql
STABLE
SECURITY DEFINER
SET search_path = pg_catalog, public
AS $function$
  SELECT private.is_admin();
$function$;

ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.progress ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.admins ENABLE ROW LEVEL SECURITY;

-- RLS controls rows; these grants also remove unnecessary table operations.
REVOKE ALL ON TABLE public.profiles, public.progress, public.admins FROM anon;
REVOKE ALL ON TABLE public.admins FROM authenticated;

REVOKE INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER
  ON TABLE public.profiles FROM authenticated;
GRANT SELECT ON TABLE public.profiles TO authenticated;
GRANT INSERT (id, email, name) ON TABLE public.profiles TO authenticated;
GRANT UPDATE (id, email, name) ON TABLE public.profiles TO authenticated;

REVOKE DELETE, TRUNCATE, REFERENCES, TRIGGER
  ON TABLE public.progress FROM authenticated;
GRANT SELECT, INSERT, UPDATE ON TABLE public.progress TO authenticated;

CREATE OR REPLACE FUNCTION public.touch_profile_activity()
RETURNS timestamptz
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = pg_catalog, public
AS $function$
DECLARE
  v_activity timestamptz;
BEGIN
  IF auth.uid() IS NULL THEN
    RAISE EXCEPTION 'Authentication required' USING ERRCODE = '42501';
  END IF;

  UPDATE public.profiles
     SET last_activity_at = pg_catalog.now()
   WHERE id = auth.uid()
     AND (last_activity_at IS NULL
          OR last_activity_at < pg_catalog.now() - interval '5 minutes')
  RETURNING last_activity_at INTO v_activity;

  IF v_activity IS NULL THEN
    SELECT p.last_activity_at INTO v_activity
      FROM public.profiles AS p
     WHERE p.id = auth.uid();
  END IF;

  IF v_activity IS NULL THEN
    RAISE EXCEPTION 'Profile is not ready' USING ERRCODE = 'P0002';
  END IF;

  RETURN v_activity;
END;
$function$;

CREATE OR REPLACE FUNCTION public.is_platform_admin()
RETURNS boolean
LANGUAGE sql
STABLE
SECURITY INVOKER
SET search_path = pg_catalog, public
AS $function$
  SELECT COALESCE(private.is_admin(), false);
$function$;

CREATE OR REPLACE FUNCTION public.admin_student_overview()
RETURNS TABLE (
  user_id uuid,
  email text,
  name text,
  registered_at timestamptz,
  last_activity_at timestamptz,
  courses jsonb
)
LANGUAGE plpgsql
STABLE
SECURITY DEFINER
SET search_path = pg_catalog, public
AS $function$
BEGIN
  IF auth.uid() IS NULL OR NOT private.is_admin() THEN
    RAISE EXCEPTION 'Administrator access required' USING ERRCODE = '42501';
  END IF;

  RETURN QUERY
  WITH course_defs(course_key, topic_count, card_count) AS (
    VALUES
      ('madkhal-fiqh-v1'::text, 31, 186),
      ('munazara-rashidiya-v1'::text, 27, 169),
      ('tafsir-muqaran-v1'::text, 22, 26),
      ('takhreej-asaneed-v1'::text, 29, 163),
      ('tareekh-tafseer-v1'::text, 43, 179),
      ('tajweed-3-v1'::text, 22, 118),
      ('hidayat-hikma-v1'::text, 22, 163)
  )
  SELECT
    u.id,
    u.email::text,
    COALESCE(
      NULLIF(pg_catalog.btrim(p.name), ''),
      NULLIF(pg_catalog.btrim(u.raw_user_meta_data ->> 'full_name'), ''),
      NULLIF(pg_catalog.btrim(u.raw_user_meta_data ->> 'name'), '')
    )::text,
    u.created_at,
    p.last_activity_at,
    COALESCE((
      SELECT pg_catalog.jsonb_object_agg(
        c.course_key,
        pg_catalog.jsonb_build_object(
          'completed',
          CASE WHEN pr.user_id IS NULL THEN 0 ELSE (
            SELECT pg_catalog.count(*)::integer
              FROM pg_catalog.generate_series(1, c.topic_count) AS topic_id(n)
             WHERE COALESCE(
               pr.state -> 'done' -> ('t' || topic_id.n::text) = 'true'::jsonb,
               false
             )
          ) END,
          'mastered',
          CASE WHEN pr.user_id IS NULL THEN 0
               WHEN c.course_key = 'tafsir-muqaran-v1' THEN (
                 SELECT pg_catalog.count(*)::integer
                   FROM (
                     SELECT pg_catalog.generate_series(1, 14) AS card_id
                     UNION ALL
                     SELECT pg_catalog.generate_series(101, 112) AS card_id
                   ) AS expected_cards
                  WHERE COALESCE(
                    pr.state -> 'mastered' -> expected_cards.card_id::text = 'true'::jsonb,
                    false
                  )
               )
               ELSE (
                 SELECT pg_catalog.count(*)::integer
                   FROM pg_catalog.generate_series(1, c.card_count) AS card_id(n)
                  WHERE COALESCE(
                    pr.state -> 'mastered' -> card_id.n::text = 'true'::jsonb,
                    false
                  )
               )
          END,
          'quiz_attempts',
          CASE WHEN pr.user_id IS NULL THEN 0 ELSE (
            SELECT pg_catalog.count(*)::integer
              FROM pg_catalog.jsonb_array_elements(
                CASE WHEN pg_catalog.jsonb_typeof(pr.state -> 'quizHist') = 'array'
                     THEN pr.state -> 'quizHist'
                     ELSE '[]'::jsonb
                END
              ) AS quiz(item)
             WHERE pg_catalog.jsonb_typeof(quiz.item) = 'object'
               AND quiz.item ->> 'mode' IN ('practice', 'exam')
               AND pg_catalog.jsonb_typeof(quiz.item -> 'ch') = 'string'
               AND pg_catalog.length(pg_catalog.btrim(quiz.item ->> 'ch')) > 0
               AND pg_catalog.jsonb_typeof(quiz.item -> 'c') = 'number'
               AND pg_catalog.jsonb_typeof(quiz.item -> 'n') = 'number'
               AND (quiz.item ->> 'c') ~ '^(0|[1-9][0-9]{0,15})$'
               AND (quiz.item ->> 'n') ~ '^[1-9][0-9]{0,15}$'
               AND (quiz.item ->> 'c')::numeric <= 9007199254740991
               AND (quiz.item ->> 'n')::numeric <= 9007199254740991
               AND (quiz.item ->> 'c')::numeric <= (quiz.item ->> 'n')::numeric
               AND (
                 quiz.item -> 't' IS NULL
                 OR (
                   pg_catalog.jsonb_typeof(quiz.item -> 't') = 'number'
                   AND (quiz.item ->> 't') ~ '^(0|[1-9][0-9]{0,15})$'
                   AND (quiz.item ->> 't')::numeric <= 9007199254740991
                 )
               )
          ) END,
          'updated_at', pr.updated_at
        )
      )
        FROM course_defs AS c
        LEFT JOIN public.progress AS pr
          ON pr.user_id = u.id AND pr.course = c.course_key
    ), '{}'::jsonb)
  FROM auth.users AS u
  LEFT JOIN public.profiles AS p ON p.id = u.id
  ORDER BY p.last_activity_at DESC NULLS LAST, u.created_at DESC;
END;
$function$;

REVOKE ALL ON FUNCTION public.touch_profile_activity() FROM PUBLIC, anon;
REVOKE ALL ON FUNCTION public.is_platform_admin() FROM PUBLIC, anon;
REVOKE ALL ON FUNCTION public.admin_student_overview() FROM PUBLIC, anon;
GRANT EXECUTE ON FUNCTION public.touch_profile_activity() TO authenticated;
GRANT EXECUTE ON FUNCTION public.is_platform_admin() TO authenticated;
GRANT EXECUTE ON FUNCTION public.admin_student_overview() TO authenticated;
