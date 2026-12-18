-- النور المبين is one book again: course key nur-mubin-1-v1 now has 36 topics and 145 cards (القاعدة الثانية
-- joined in). nur-mubin-2-v1 leaves the admin totals; it stays an accepted course key so that any visits
-- already recorded under it remain valid. Only the course lists change. Safe whether or not
-- 20261218090000_add_nur_mubin_course.sql was applied.
BEGIN;

ALTER TABLE public.course_activity DROP CONSTRAINT IF EXISTS course_activity_course_check;
ALTER TABLE public.course_activity ADD CONSTRAINT course_activity_course_check CHECK (course IN (
  'madkhal-fiqh-v1',
  'munazara-rashidiya-v1',
  'tafsir-muqaran-v1',
  'takhreej-asaneed-v1',
  'tareekh-tafseer-v1',
  'tajweed-3-v1',
  'hidayat-hikma-v1',
  'hidaya-1-v1',
  'baydawi-1-v1',
  'minhaj-1-v1',
  'nur-mubin-1-v1',
  'nur-mubin-2-v1'
));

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
    'hidayat-hikma-v1',
    'hidaya-1-v1',
    'baydawi-1-v1',
  'minhaj-1-v1',
  'nur-mubin-1-v1',
  'nur-mubin-2-v1'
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
      ('hidayat-hikma-v1'::text, 22, 163),
      ('hidaya-1-v1'::text, 37, 122),
      ('baydawi-1-v1'::text, 41, 103),
      ('minhaj-1-v1'::text, 21, 75),
      ('nur-mubin-1-v1'::text, 36, 145)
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

COMMIT;
