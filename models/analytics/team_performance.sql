{{ config(
    schema='analytics',
    materialized='table'
) }}

WITH base AS (
    SELECT
        m.id AS match_id,
        m.season,
        m.winner,
        m.team1,
        m.team2,
        m.city,
        d.batting_team,
        d.total_runs
    FROM {{ ref('stg_matches') }} m
    JOIN {{ ref('stg_deliveries') }} d
        ON m.id = d.match_id
),

team_run_wicket AS (
    SELECT
        batting_team AS team,
        season,
        SUM(total_runs) AS total_runs
    FROM base
    GROUP BY batting_team, season
),

team_wins AS (
    SELECT
        winner AS team,
        season,
        COUNT(*) AS wins
    FROM {{ ref('stg_matches') }}
    WHERE winner IS NOT NULL
    GROUP BY winner, season
),

team_performance AS (
    SELECT
        trw.team,
        trw.season,
        trw.total_runs,
        COALESCE(tw.wins, 0) AS wins,
        COUNT(DISTINCT b.match_id) AS matches_played,
        ROUND((COALESCE(tw.wins, 0)::numeric / NULLIF(COUNT(DISTINCT b.match_id), 0)) * 100, 2) AS win_percentage,
        ROUND(trw.total_runs::numeric / NULLIF(COUNT(DISTINCT b.match_id), 0), 2) AS avg_runs_per_match
    FROM team_run_wicket trw
    LEFT JOIN team_wins tw
        ON trw.team = tw.team AND trw.season = tw.season
    LEFT JOIN base b
        ON trw.team = b.batting_team AND trw.season = b.season
    GROUP BY trw.team, trw.season, trw.total_runs, tw.wins
)

SELECT * FROM team_performance
