import pandas as pd
import json

# ------------------------------
# Process Match Results
# ------------------------------

with open('t20-json-files/t20_wc_match_results.json') as f:
    data = json.load(f)

df_match = pd.DataFrame(data[0]['matchSummary'])
print("Match data loaded:", df_match.shape)
print(df_match.head())

# Use scorecard as match_id
df_match.rename({'scorecard': 'match_id'}, axis=1, inplace=True)

# Create match_ids_dict for mapping
match_ids_dict = {}
for index, row in df_match.iterrows():
    key1 = row['team1'] + ' Vs ' + row['team2']
    key2 = row['team2'] + ' Vs ' + row['team1']
    match_ids_dict[key1] = row['match_id']
    match_ids_dict[key2] = row['match_id']

# ------------------------------
# Process Batting Results
# ------------------------------

with open('t20-json-files/t20_wc_batting_summary.json') as f:
    data = json.load(f)
    all_records = []
    for rec in data:
        all_records.extend(rec['battingSummary'])

df_batting = pd.DataFrame(all_records)

# Add out/not_out column
df_batting['out/not_out'] = df_batting.dismissal.apply(lambda x: "out" if len(x) > 0 else "not_out")
df_batting.drop(columns=["dismissal"], inplace=True)

# Add match_id using match name
df_batting['match_id'] = df_batting['match'].map(match_ids_dict)

# Clean batsmanName
df_batting['batsmanName'] = df_batting['batsmanName'].apply(lambda x: x.replace('â€', '').replace('\xa0', ''))

print("Batting data loaded:", df_batting.shape)
print(df_batting.head())

# ------------------------------
# Process Bowling Results
# ------------------------------

with open('t20-json-files/t20_wc_bowling_summary.json') as f:
    data = json.load(f)
    all_records = []
    for rec in data:
        all_records.extend(rec['bowlingSummary'])

df_bowling = pd.DataFrame(all_records)
df_bowling['match_id'] = df_bowling['match'].map(match_ids_dict)

print("Bowling data loaded:", df_bowling.shape)
print(df_bowling.head())

# ------------------------------
# Process Player Info
# ------------------------------

with open('t20-json-files/t20_wc_player_info.json') as f:
    data = json.load(f)

df_players = pd.DataFrame(data)

# Clean player names
df_players['name'] = df_players['name'].apply(lambda x: x.replace('â€', '').replace('†', '').replace('\xa0', ''))

print("Player info loaded:", df_players.shape)
print(df_players[df_players['team'] == 'India'].head())

# ------------------------------
# Optional: Save Cleaned Data
# ------------------------------

df_match.to_csv("t20-csv-files/dim_match_summary.csv", index=False)
df_batting.to_csv("t20-csv-files/fact_bating_summary.csv", index=False)
df_bowling.to_csv("t20-csv-files/fact_bowling_summary.csv", index=False)
df_players.to_csv("t20-csv-files/dim_players.csv", index=False)

print("✅ All data cleaned and saved as CSV files.")
