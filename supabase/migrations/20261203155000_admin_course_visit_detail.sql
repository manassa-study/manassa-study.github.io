-- Add authenticated per-course visit windows and expose only an admin summary.
-- A visit is counted at most once per user/course in a rolling 30-minute window.
-- No historic visit count can be reconstructed from the legacy progress snapshots.
BEGIN;

CREATE TABLE IF NOT EXISTS public.course_activity (
  user_id uuid NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  course text NOT NULL CHECK (course IN (
    'madkhal-fiqh-v1',
    'munazara-rashidiya-v1',
    'tafsir-muqaran-v1',
    'takhreej-asaneed-v1',
    'tareekh-tafseer-v1',
    'tajweed-3-v1',
    'hidayat-hikma-v1'
  )),
  visit_count bigint NOT NULL DEFAULT 1 CHECK (visit_count > 0),
  first_visited_at timestamptz NOT NULL DEFAULT pg_catalog.now(),
  last_visited_at timestamptz NOT NULL DEFAULT pg_catalog.now(),
  PRIMARY KEY (user_id, course)
);

ALTER TABLE public.course_activity ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON TABLE public.course_activity FROM PUBLIC, anon, authenticated;

CREATE OR REPLACE FUNCTION public.record_course_visit(p_course text)
RETURNS void
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = pg_catalog, public
AS $function$
DECLARE
  v_user uuid := auth.uid();
  v_now timestamptz := pg_catalog.now();
BEGIN
  IF v_user IS NULL THEN
    RAISE EXCEPTION 'Authentication required' USING ERRCODE = '42501';
  END IF;

  IF p_course IS NULL OR p_course NOT IN (
    'madkhal-fiqh-v1',
    'munazara-rashidiya-v1',
    'tafsir-muqaran-v1',
    'takhreej-asaneed-v1',
    'tareekh-tafseer-v1',
    'tajweed-3-v1',
    'hidayat-hikma-v1'
  ) THEN
    RAISE EXCEPTION 'Unknown course' USING ERRCODE = '22023';
  END IF;

  INSERT INTO public.course_activity AS existing
    (user_id, course, visit_count, first_visited_at, last_visited_at)
  VALUES
    (v_user, p_course, 1, v_now, v_now)
  ON CONFLICT (user_id, course) DO UPDATE
    SET visit_count = existing.visit_count
      + CASE
          WHEN existing.last_visited_at <= v_now - interval '30 minutes'
          THEN 1 ELSE 0
        END,
        last_visited_at = v_now;
END;
$function$;

REVOKE ALL ON FUNCTION public.record_course_visit(text) FROM PUBLIC, anon;
GRANT EXECUTE ON FUNCTION public.record_course_visit(text) TO authenticated;

CREATE OR REPLACE FUNCTION public.admin_student_overview_with_visits()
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
  SELECT
    overview.user_id,
    overview.email,
    overview.name,
    overview.registered_at,
    overview.last_activity_at,
    COALESCE((
      SELECT pg_catalog.jsonb_object_agg(
        course.key,
        course.value || pg_catalog.jsonb_build_object(
          'visit_count', COALESCE(activity.visit_count, 0),
          'last_visited_at', activity.last_visited_at
        )
      )
      FROM pg_catalog.jsonb_each(overview.courses) AS course(key, value)
      LEFT JOIN public.course_activity AS activity
        ON activity.user_id = overview.user_id
       AND activity.course = course.key
    ), '{}'::jsonb)
  FROM public.admin_student_overview() AS overview;
END;
$function$;

REVOKE ALL ON FUNCTION public.admin_student_overview_with_visits() FROM PUBLIC, anon;
GRANT EXECUTE ON FUNCTION public.admin_student_overview_with_visits() TO authenticated;

COMMIT;
