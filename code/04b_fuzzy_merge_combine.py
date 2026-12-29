"""
Step 4b: Add NFL Combine results to the merged salary + stats data.
Same name cleaning as 4a. A combine record is attached only when the names are
at least 80% similar; every salary/stats row is kept either way, and combine
columns get a "Combine_" prefix so they don't clash with existing columns.
Result: 31,847 rows, 5,630 with combine data attached.
"""
import pandas as pd
from difflib import SequenceMatcher

df1 = pd.read_csv('merged_stats_and_financials.csv')
df2 = pd.read_csv('nfl_combine_2010_2025.csv')
df2['Year'] = pd.to_numeric(df2['Year'], errors='coerce')

# --- Standardize names the same way as step 4a ---
for df in [df1, df2]:
    df['Name'] = df['Name'].str.upper()
    for ch in ['.', ',', "'", '-']:
        df['Name'] = df['Name'].str.replace(ch, '', regex=False)
    df['Name'] = df['Name'].str.split().str.join(' ')


def remove_prefix_suffix(name):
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
df2['Name'] = df2['Name'].apply(remove_prefix_suffix)


def find_best_match(name, choices):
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


years = sorted(set(df1['Year'].unique()) & set(df2['Year'].unique()))
merged_data = []

for year in years:
    df1_year = df1[df1['Year'] == year]
    df2_year = df2[df2['Year'] == year]
    df2_names = df2_year['Name'].tolist()

    for _, row in df1_year.iterrows():
        best_match, match_score = find_best_match(row['Name'], df2_names)
        merged_row = row.to_dict()
        if best_match and match_score >= 0.8:   # 80% similarity threshold
            match = df2_year[df2_year['Name'] == best_match].iloc[0]
            for col in match.index:
                if col not in ['Year', 'Name']:
                    merged_row[f'Combine_{col}'] = match[col]
        merged_data.append(merged_row)

merged_df = pd.DataFrame(merged_data)
merged_df.to_csv('merged_with_combine.csv', index=False)
print(f"Total rows: {len(merged_df)}")
print(f"Rows with combine data: {merged_df['Combine_College'].notna().sum()}")
