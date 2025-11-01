{{ config(
    schema='analytics',
    materialized='table'
) }}

WITH base AS (
    SELECT
        d.match_id,
        m.season,
        d.striker AS player_name_delivery, 
        d.batting_team,
        d.bowler,
        d.total_runs,
        d.player_dismissed,
        d.dismissal_kind
    FROM {{ ref('stg_deliveries') }} d
    JOIN {{ ref('stg_matches') }} m
        ON d.match_id = m.id
),

player_stats AS (
    SELECT
        player_name_delivery AS player_name,
        season,
        batting_team,
        COUNT(DISTINCT match_id) AS matches_played,
        SUM(total_runs) AS runs_scored,
        COUNT(player_dismissed) FILTER (WHERE player_dismissed = player_name_delivery) AS dismissals,
        ROUND(
            CASE
                WHEN COUNT(player_dismissed) FILTER (WHERE player_dismissed = player_name_delivery) > 0
                THEN SUM(total_runs)::numeric /
                     COUNT(player_dismissed) FILTER (WHERE player_dismissed = player_name_delivery)
                ELSE SUM(total_runs)::numeric
            END, 2
        ) AS batting_average,
        ROUND(
            (SUM(total_runs)::numeric / NULLIF(COUNT(*), 0)) * 100, 2
        ) AS strike_rate
    FROM base
    GROUP BY player_name_delivery, season, batting_team 
)

SELECT * FROM player_stats