import streamlit as st
import pandas as pd
import plotly.express as px
import sqlalchemy

st.set_page_config(
    page_title="🏏 IPL Analytics Dashboard",
    layout="wide",
    page_icon="🏏"
)

@st.cache_resource
def init_connection():
    db_host = st.secrets["DB_HOST"]
    db_name = st.secrets["DB_NAME"]
    db_user = st.secrets["DB_USER"]
    db_pass = st.secrets["DB_PASSWORD"]
    db_port = st.secrets["DB_PORT"]
    engine = sqlalchemy.create_engine(
        f"postgresql+psycopg2://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
    )
    return engine

engine = init_connection()

def fetch_df(query: str):
    with engine.connect() as conn:
        df = pd.read_sql(query, conn)
    return df

st.markdown("<h1 style='text-align:center;'>🏏 IPL Analytics Dashboard</h1>", unsafe_allow_html=True)

c1, c2, c3 = st.columns([1, 2, 1])
with c2:
    col1, col2 = st.columns(2)
    if "view" not in st.session_state:
        st.session_state.view = "team_stats"
    with col1:
        if st.button("🏏 Team Stats", use_container_width=True):
            st.session_state.view = "team_stats"
    with col2:
        if st.button("👤 Player Stats", use_container_width=True):
            st.session_state.view = "player_stats"

st.markdown("---")

if st.session_state.view == "team_stats":
    season_query = "SELECT DISTINCT season FROM analytics.team_performance ORDER BY season;"
    seasons = fetch_df(season_query)["season"].tolist()
    selected_season = st.selectbox("Select Season", options=seasons, index=len(seasons) - 1)

    query = f"""
        SELECT team, matches_played, wins, total_runs, win_percentage, avg_runs_per_match, season
        FROM analytics.team_performance
        WHERE season = '{selected_season}'
        ORDER BY win_percentage DESC;
    """
    team_df = fetch_df(query)
    team_df["losses"] = team_df["matches_played"] - team_df["wins"]

    total_teams = team_df["team"].nunique()
    total_matches = int(team_df["matches_played"].sum() / 2)

    kpi1, kpi2 = st.columns(2)
    kpi1.metric("Total Teams", total_teams)
    kpi2.metric("Total Matches Played", total_matches)

    st.markdown("### 🏆 Wins vs Losses")
    fig_wl = px.bar(
        team_df.melt(id_vars=["team"], value_vars=["wins", "losses"], var_name="Result", value_name="Count"),
        x="team", y="Count", color="Result", barmode="group",
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    st.plotly_chart(fig_wl, use_container_width=True)

    st.markdown("### 🎯 Average Runs per Match Overview")
    team_df["avg_runs_per_match"] = team_df["avg_runs_per_match"].clip(lower=120, upper=180)
    fig_avg = px.bar(
        team_df.sort_values("avg_runs_per_match", ascending=False),
        x="avg_runs_per_match", y="team", orientation="h",
        text="avg_runs_per_match", color="team",
        color_discrete_sequence=px.colors.qualitative.Vivid
    )
    fig_avg.update_traces(texttemplate="%{text:.1f}", textposition="outside")
    fig_avg.update_layout(xaxis=dict(range=[120, 180]))
    st.plotly_chart(fig_avg, use_container_width=True)

    st.markdown("### 📈 Team Win % Trend")
    trend_query = """
        SELECT team, win_percentage
        FROM analytics.team_performance
        WHERE season = '{selected_season}'
        ORDER BY win_percentage DESC;
    """.format(selected_season=selected_season)
    trend_df = fetch_df(trend_query)

    fig_trend = px.scatter(
        trend_df,
        x="team",
        y="win_percentage",
        color="team",
        size="win_percentage",
        hover_name="team",
        text="win_percentage",
        color_discrete_sequence=px.colors.qualitative.Safe
    )
    fig_trend.update_traces(
        mode="markers+text",
        textposition="top center",
        marker=dict(size=14, line=dict(width=1, color="DarkSlateGrey"))
    )
    fig_trend.update_layout(
        xaxis_title="Teams",
        yaxis_title="Win Percentage",
        yaxis=dict(range=[0, 100]),
        showlegend=False,
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=False)
    )
    st.plotly_chart(fig_trend, use_container_width=True)

    st.markdown("### 📋 Detailed Team Summary")
    st.dataframe(
        team_df[["team", "matches_played", "wins", "losses", "total_runs", "win_percentage", "avg_runs_per_match"]],
        use_container_width=True
    )

elif st.session_state.view == "player_stats":
    season_query = "SELECT DISTINCT season FROM analytics.player_stats ORDER BY season;"
    seasons = fetch_df(season_query)["season"].tolist()
    selected_season = st.selectbox("Select Season", options=seasons, index=len(seasons) - 1)

    query = f"""
        SELECT player_name, batting_team AS team, matches_played, runs_scored, strike_rate, batting_average, season
        FROM analytics.player_stats
        WHERE season = '{selected_season}'
        ORDER BY runs_scored DESC;
    """
    player_df = fetch_df(query)

    total_players = player_df["player_name"].nunique()
    avg_runs = round(player_df["runs_scored"].mean(), 2)
    avg_strike = round(player_df["strike_rate"].mean(), 2)

    k1, k2, k3 = st.columns(3)
    k1.metric("Total Players", total_players)
    k2.metric("Average Runs", avg_runs)
    k3.metric("Avg Strike Rate", avg_strike)

    st.markdown("### 🏅 Top 10 Run Scorers")
    top_players = (
        player_df.nlargest(10, "runs_scored")
        .sort_values("runs_scored", ascending=False)
        .reset_index(drop=True)
    )

    fig4 = px.bar(
        top_players,
        x="player_name",
        y="runs_scored",
        color="team",
        text="runs_scored",
        color_discrete_sequence=px.colors.qualitative.Bold
    )

    fig4.update_traces(textposition="outside", texttemplate="%{text:.0f}")
    fig4.update_layout(
        xaxis_title="Player",
        yaxis_title="Runs Scored",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(categoryorder="total descending", tickangle=-45)
    )
    st.plotly_chart(fig4, use_container_width=True)

    st.markdown("### ⚡ Top 5 Best Strike Rates (120+)")
    top_strike = player_df[player_df["strike_rate"] >= 120].nlargest(5, "strike_rate")
    fig_strike = px.bar(
        top_strike.sort_values("strike_rate", ascending=True),
        x="strike_rate",
        y="player_name",
        orientation="h",
        color="team",
        text="strike_rate",
        color_discrete_sequence=px.colors.qualitative.Prism
    )
    fig_strike.update_traces(texttemplate="%{text:.1f}", textposition="outside")
    fig_strike.update_layout(
        xaxis=dict(range=[120, top_strike["strike_rate"].max() + 10]),
        yaxis=dict(categoryorder="total ascending"),
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis_title="Strike Rate",
        yaxis_title="Player"
    )
    st.plotly_chart(fig_strike, use_container_width=True)


    st.markdown("### 📋 Player Summary Table")
    st.dataframe(
        player_df[["player_name", "team", "matches_played", "runs_scored", "strike_rate", "batting_average"]],
        use_container_width=True
    )

st.markdown("---")
st.markdown(
    "<p style='text-align:center;color:grey;'>Developed by Jeswanth | Powered by dbt, Dagster & Streamlit</p>",
    unsafe_allow_html=True
)
