import streamlit as st
import pandas as pd

# Load Data
df_match = pd.read_csv("t20-csv-files/dim_match_summary.csv")
df_batting = pd.read_csv("t20-csv-files/fact_bating_summary.csv")
df_bowling = pd.read_csv("t20-csv-files/fact_bowling_summary.csv")
df_players = pd.read_csv("t20-csv-files/dim_players.csv")

st.set_page_config(page_title="T20 World Cup Dashboard", layout="wide")
st.title("🏆 T20 World Cup Cricket Dashboard")

# Sidebar filter
teams = sorted(df_match['team1'].unique())
team = st.sidebar.selectbox("Select Team", teams)

# -------------------------------
# Select Playing 11
# -------------------------------
st.sidebar.markdown("---")
st.sidebar.subheader("👥 Select Playing 11")
team_players = df_players[df_players['team'] == team]['name'].tolist()
selected_players = st.sidebar.multiselect("Choose up to 11 players", team_players, max_selections=11)

# Filter match data
team_matches = df_match[(df_match['team1'] == team) | (df_match['team2'] == team)]
team_batting = df_batting[df_batting['match_id'].isin(team_matches['match_id'])]
team_bowling = df_bowling[df_bowling['match_id'].isin(team_matches['match_id'])]

if selected_players:
    st.subheader("Performance of Selected Playing 11")

    # Batting Performance
    st.markdown("#### 🏏 Batting Summary")
    batting_11 = df_batting[df_batting['batsmanName'].isin(selected_players)]
    batting_summary = (
        batting_11.groupby('batsmanName')
        .agg({'runs': 'sum', 'balls': 'sum', '4s': 'sum', '6s': 'sum'})
        .sort_values('runs', ascending=False)
    )
    st.dataframe(batting_summary)

    # Bowling Performance
    st.markdown("#### 🎯 Bowling Summary")
    bowling_11 = df_bowling[df_bowling['bowlerName'].isin(selected_players)]
    bowling_summary = (
        bowling_11.groupby('bowlerName')
        .agg({'overs': 'sum', 'runs': 'sum', 'wickets': 'sum', 'economy': 'mean'})
        .sort_values('wickets', ascending=False)
    )
    st.dataframe(bowling_summary)

    # Contribution % of selected players
    st.markdown("#### 📊 Contribution % of Playing 11")

    total_team_runs = team_batting['runs'].sum()
    total_team_wickets = team_bowling['wickets'].sum()

    selected_runs = batting_11['runs'].sum()
    selected_wickets = bowling_11['wickets'].sum()

    col1, col2 = st.columns(2)
    col1.metric("🏏 Batting Contribution", f"{(selected_runs / total_team_runs * 100):.2f} %")
    col2.metric("🎯 Bowling Contribution", f"{(selected_wickets / total_team_wickets * 100):.2f} %")

# -------------------------------
# Team Match Summary
# -------------------------------
st.subheader(f"📋 Match Summary for {team}")
st.dataframe(team_matches)

wins = team_matches[team_matches['winner'] == team].shape[0]
losses = team_matches[(team_matches['winner'] != team) & (team_matches['winner'] != 'No Result')].shape[0]
no_results = team_matches[team_matches['winner'] == 'No Result'].shape[0]

col1, col2, col3 = st.columns(3)
col1.metric("🏆 Wins", wins)
col2.metric("❌ Losses", losses)
col3.metric("⛅ No Result", no_results)

# -------------------------------
# Team Batting Stats
# -------------------------------
st.subheader(f"🏏 Top 5 Batters - {team}")
top_batters = team_batting.groupby('batsmanName')['runs'].sum().sort_values(ascending=False).head(5)
st.bar_chart(top_batters)

# -------------------------------
# Team Bowling Stats
# -------------------------------
st.subheader(f"🎯 Top 5 Bowlers - {team}")
top_bowlers = team_bowling.groupby('bowlerName')['wickets'].sum().sort_values(ascending=False).head(5)
st.bar_chart(top_bowlers)

# -------------------------------
# Extra: Global Top 10 Batters
# -------------------------------
st.subheader("🌍 Top 10 Run Scorers (All Teams)")
global_batters = df_batting.groupby('batsmanName')['runs'].sum().sort_values(ascending=False).head(10)
st.bar_chart(global_batters)

# -------------------------------
# Extra: Global Top 10 Bowlers
# -------------------------------
st.subheader("🌍 Top 10 Wicket Takers (All Teams)")
global_bowlers = df_bowling.groupby('bowlerName')['wickets'].sum().sort_values(ascending=False).head(10)
st.bar_chart(global_bowlers)

# -------------------------------
# Extra: Match-wise Runs Distribution (Line Chart)
# -------------------------------
st.subheader(f"📈 Match-wise Runs - {team}")
runs_by_match = (
    team_batting.groupby(['match_id'])['runs']
    .sum()
    .reset_index()
    .sort_values('match_id')
)
st.line_chart(runs_by_match.set_index('match_id'))

# -------------------------------
# Extra: Player Info Table (Searchable)
# -------------------------------
st.subheader("🧑‍💼 Player Information")
search = st.text_input("Search player name")
filtered_players = df_players[df_players['name'].str.contains(search, case=False)] if search else df_players
st.dataframe(filtered_players)

# -------------------------------
# Extra: Player Comparison Tool
# -------------------------------
st.subheader("🌚 Compare Two Players")

player_list = sorted(df_players['name'].unique())
player1 = st.selectbox("Select Player 1", player_list, index=0)
player2 = st.selectbox("Select Player 2", player_list, index=1)

if player1 and player2:
    st.markdown(f"### ⚔️ Comparison between **{player1}** and **{player2}**")

    # Batting
    bat1 = df_batting[df_batting['batsmanName'] == player1]
    bat2 = df_batting[df_batting['batsmanName'] == player2]

    bat_summary = pd.DataFrame({
        'Player': [player1, player2],
        'Total Runs': [bat1['runs'].sum(), bat2['runs'].sum()],
        'Strike Rate': [bat1['SR'].astype(float).mean(), bat2['SR'].astype(float).mean()],
        'Fours': [bat1['4s'].sum(), bat2['4s'].sum()],
        'Sixes': [bat1['6s'].sum(), bat2['6s'].sum()]
    })

    st.dataframe(bat_summary)

    # Bowling
    bowl1 = df_bowling[df_bowling['bowlerName'] == player1]
    bowl2 = df_bowling[df_bowling['bowlerName'] == player2]

    bowl_summary = pd.DataFrame({
        'Player': [player1, player2],
        'Wickets': [bowl1['wickets'].sum(), bowl2['wickets'].sum()],
        'Economy': [bowl1['economy'].mean(), bowl2['economy'].mean()],
        'Overs': [bowl1['overs'].sum(), bowl2['overs'].sum()]
    })

    st.dataframe(bowl_summary)

# -------------------------------
# Extra: Venue-wise Performance
# -------------------------------
st.subheader(f"📍 Venue-wise Wins - {team}")
venue_stats = team_matches[team_matches['winner'] == team].groupby('ground').size().sort_values(ascending=False)
st.bar_chart(venue_stats)

# -------------------------------
# Extra: Match Prediction (Simple Stats Based)
# -------------------------------
st.subheader("🔮 Match Outcome Prediction (Basic Stats)")

team1 = st.selectbox("Choose Team 1", teams, key='team1')
team2 = st.selectbox("Choose Team 2", teams, key='team2')

if team1 and team2 and team1 != team2:
    team1_wins = df_match[(df_match['team1'] == team1) | (df_match['team2'] == team1)]
    team1_total_wins = team1_wins[team1_wins['winner'] == team1].shape[0]

    team2_wins = df_match[(df_match['team1'] == team2) | (df_match['team2'] == team2)]
    team2_total_wins = team2_wins[team2_wins['winner'] == team2].shape[0]

    predicted = team1 if team1_total_wins > team2_total_wins else team2

    st.markdown(f"🏑 Based on past data, **{predicted}** has higher chance to win.")
