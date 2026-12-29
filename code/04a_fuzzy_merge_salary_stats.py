"""
Step 4a: Merge salaries (Spotrac) with stats (nflverse) by year and player name.
The two sources spell names differently ("J.J. Watt" vs "JJ Watt", "Jr." vs no suffix),
so names are standardized first and then fuzzy-matched within each year.
"""
import pandas as pd
from difflib import SequenceMatcher

df1 = pd.read_csv('nfl_panel_data_2011_2030.csv')   # salaries
df2 = pd.read_csv('merged_stats_2010_2025.csv')     # stats

# --- Standardize names: uppercase, no punctuation, single spaces ---
df1['Name'] = df1['Name'].str.upper()
df2['player_display_name'] = df2['player_display_name'].str.upper()

for col, df in [('Name', df1), ('player_display_name', df2)]:
    for ch in ['.', ',', "'", '-']:
        df[col] = df[col].str.replace(ch, '', regex=False)
    df[col] = df[col].str.split().str.join(' ')


def remove_prefix_suffix(name):
    """Drop titles (MR, DR) and suffixes (JR, SR, II, III...)."""
    if pd.isna(name):
        return ""
    prefixes = ['MR', 'MRS', 'MS', 'DR']
    suffixes = ['JR', 'SR', 'II', 'III', 'IV', 'V']
    words = str(name).split()
    if len(words) > 1:
        if words[0] in prefixes:
            words = words[1:]
        if len(words) > 0 and words[-1] in suffixes:
            words = words[:-1]
    return ' '.join(words)


df1['Name'] = df1['Name'].apply(remove_prefix_suffix)
df2['player_display_name'] = df2['player_display_name'].apply(remove_prefix_suffix)


def find_best_match(name, choices):
    """Return the most similar name in choices and its similarity score (0-1)."""
    if pd.isna(name):
        return None, 0
    best_match, best_score = None, 0
    for choice in choices:
        if pd.isna(choice):
            continue
        score = SequenceMatcher(None, name, choice).ratio()
        if score > best_score:
            best_score, best_match = score, choice
    return best_match, best_score


# --- Match within each year both files cover ---
years = sorted(set(df1['Year'].unique()) & set(df2['season'].unique()))
merged_data = []

for year in years:
    df1_year = df1[df1['Year'] == year]
    df2_year = df2[df2['season'] == year]
    df2_names = df2_year['player_display_name'].tolist()

    for _, row in df1_year.iterrows():
        best_match, match_score = find_best_match(row['Name'], df2_names)
        merged_row = row.to_dict()
        merged_row['match_percentage'] = match_score * 100
        if best_match:
            match = df2_year[df2_year['player_display_name'] == best_match].iloc[0]
            merged_row.update(match.to_dict())
        merged_data.append(merged_row)

merged_df = pd.DataFrame(merged_data)
merged_df.to_csv('merged_stats_and_financials.csv', index=False)
print(f"Saved {len(merged_df)} rows")
