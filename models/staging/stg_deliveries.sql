{{ config(materialized = 'view') }}

WITH source AS (
    SELECT *
    FROM {{ source('raw', 'deliveries') }}
),
team_mapping AS (
    SELECT *
    FROM {{ ref('team_name_mapping') }}
),
cleaned AS (
    SELECT -- Foreign Key
        CAST(s.match_id AS INT) AS match_id,
        (CAST(s.match_id AS TEXT) || '-' || CAST(s.inning AS TEXT) || '-' || CAST(s.over AS TEXT) || '-' || CAST(s.ball AS TEXT)) AS ball_id, 
        CAST(s.inning AS INT) AS inning,
        CAST(s.over AS INT) AS over,
        CAST(s.ball AS INT) AS ball,
        COALESCE(t_bat.new_name, INITCAP(TRIM(s.batting_team))) AS batting_team,
        COALESCE(t_bowl.new_name, INITCAP(TRIM(s.bowling_team))) AS bowling_team,
        INITCAP(TRIM(s.batter)) AS striker,
        INITCAP(TRIM(s.bowler)) AS bowler,
        INITCAP(TRIM(s.non_striker)) AS non_striker,
        INITCAP(TRIM(s.fielder)) AS fielder,
        CAST(s.batsman_runs AS INT) AS batsman_runs,
        CAST(s.extra_runs AS INT) AS extras,
        CAST(s.total_runs AS INT) AS total_runs,
        LOWER(TRIM(s.extras_type)) AS extras_type,
        CASE
            WHEN LOWER(TRIM(s.is_wicket)) IN ('1', 'true', 't', 'yes') THEN TRUE
            ELSE FALSE
        END AS is_wicket,
        INITCAP(TRIM(s.player_dismissed)) AS player_dismissed,
        LOWER(TRIM(s.dismissal_kind)) AS dismissal_kind
    FROM source s
    LEFT JOIN team_mapping t_bat ON LOWER(TRIM(s.batting_team)) = LOWER(TRIM(t_bat.old_name))
    LEFT JOIN team_mapping t_bowl ON LOWER(TRIM(s.bowling_team)) = LOWER(TRIM(t_bowl.old_name))
)

SELECT *
FROM cleaned
WHERE 
    inning BETWEEN 1 AND 4
    AND over BETWEEN 1 AND 20
    AND ball BETWEEN 1 AND 6