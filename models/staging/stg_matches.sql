{{ config(materialized = 'view') }}

WITH source AS (
    SELECT *
    FROM {{ source('raw', 'matches') }}
),
team_mapping AS (
    SELECT *
    FROM {{ ref('team_name_mapping') }}
),
cleaned AS (
    SELECT -- Primary Key
        id,
        TRIM(season) AS season,
        CASE
            WHEN city ILIKE '%bangalore%' THEN 'Bengaluru'
            ELSE INITCAP(TRIM(city))
        END AS city,
        CAST(date AS DATE) AS match_date,
        LOWER(TRIM(match_type)) AS match_type,
        player_of_match,
        INITCAP(TRIM(venue)) AS venue,
        
        COALESCE(tm1.new_name, INITCAP(TRIM(s.team1))) AS team1,
       
        COALESCE(tm2.new_name, INITCAP(TRIM(s.team2))) AS team2,
 
        COALESCE(tw.new_name, INITCAP(TRIM(s.toss_winner))) AS toss_winner,
        CASE
            WHEN LOWER(TRIM(s.result)) IN ('tie', 'no result') THEN NULL
            -- Apply canonicalization if a result exists
            ELSE COALESCE(w.new_name, INITCAP(TRIM(s.winner)))
        END AS winner,
        
        LOWER(TRIM(toss_decision)) AS toss_decision,
        LOWER(TRIM(result)) AS result,
        NULLIF(TRIM(result_margin), 'NA')::INT AS result_margin,
        NULLIF(TRIM(target_runs), 'NA')::INT AS target_runs,
        NULLIF(TRIM(target_overs), 'NA')::FLOAT AS target_overs,
        CASE
            WHEN LOWER(TRIM(super_over)) IN ('1', 'yes', 'true') THEN TRUE
            ELSE FALSE
        END AS super_over,
        INITCAP(TRIM(umpire1)) AS umpire1,
        INITCAP(TRIM(umpire2)) AS umpire2
    FROM source s
    LEFT JOIN team_mapping tm1 ON LOWER(TRIM(s.team1)) = LOWER(TRIM(tm1.old_name))
    LEFT JOIN team_mapping tm2 ON LOWER(TRIM(s.team2)) = LOWER(TRIM(tm2.old_name))
    LEFT JOIN team_mapping tw ON LOWER(TRIM(s.toss_winner)) = LOWER(TRIM(tw.old_name))
    LEFT JOIN team_mapping w ON LOWER(TRIM(s.winner)) = LOWER(TRIM(w.old_name))
)

SELECT *
FROM cleaned