"""
Step 3: NFL player stats from nflverse, 2010-2025
Combines the season-level "regpost" (regular + postseason) player stats files
downloaded from github.com/nflverse/nflverse-data/releases/tag/stats_player.
All years share the same 113 columns, so they stack directly.
"""
import pandas as pd
import os

folder = os.path.expanduser("~/Downloads/")

files = [folder + f'stats_player_regpost_{year}.csv' for year in range(2010, 2026)]

df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
df.to_csv(folder + 'merged_stats_2010_2025.csv', index=False)

print(f"Merged {len(files)} files, {len(df)} total rows")
