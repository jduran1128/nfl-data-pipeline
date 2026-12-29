# NFL Data Pipeline: Web Scraping, Cleaning & Fuzzy Matching

**Joshua Duran** · Data Analysis course with Dr. Barnes, UTEP · Fall 2025 · Python (pandas, requests, BeautifulSoup, difflib)

I built a four-step pipeline that collects NFL data from three different sources and joins it into one player-by-season dataset linking athletic testing, on-field stats and contracts. The hard part wasn't collecting the data. It was getting three sources that spell player names differently to line up correctly.

## Key results

| Item | Result |
|---|---|
| Sources combined | NFL Combine results, Spotrac salaries and contracts, nflverse player stats |
| Spotrac pages scraped | 240 (12 money categories × 20 years, 2011–2030) |
| nflverse files merged | 16 seasons (2010–2025), 113 stat columns each |
| Final dataset | 31,847 player-season rows |
| Rows with combine data attached | 5,630 |
| Match rule | Names standardized, then fuzzy-matched within each year; combine data attached at 80%+ similarity |

## The pipeline

| Step | Script | What it does | Output |
|---|---|---|---|
| 1 | [`01_combine_scrape.py`](code/01_combine_scrape.py) | Scrapes NFL Combine results (height, weight, 40-yard dash, bench, vertical, broad jump, shuttle, 3-cone, Wonderlic) for 2010–2025 | `nfl_combine_2010_2025.csv` |
| 2 | [`02_spotrac_salary_scrape.py`](code/02_spotrac_salary_scrape.py) | Scrapes 12 contract and salary categories from Spotrac for 2011–2030 and builds a panel with one row per player per year | `nfl_panel_data_2011_2030.csv` |
| 3 | [`03_nflverse_stats_merge.py`](code/03_nflverse_stats_merge.py) | Stacks season-level player stats from nflverse into one file | `merged_stats_2010_2025.csv` |
| 4a | [`04a_fuzzy_merge_salary_stats.py`](code/04a_fuzzy_merge_salary_stats.py) | Cleans names and fuzzy-matches salaries to stats within each year | `merged_stats_and_financials.csv` |
| 4b | [`04b_fuzzy_merge_combine.py`](code/04b_fuzzy_merge_combine.py) | Fuzzy-matches combine results onto the merged file at an 80% threshold | `merged_with_combine.csv` |

## Problems I had to solve

- **Bot protection.** The combine site blocked automated requests for most years, so I copied those tables by hand and used pandas to clean them into the same format as the scraped years.
- **Duplicate rows.** Each Spotrac ranking page lists players in a different order, so merging 12 categories created repeated rows (one player showed up about 200 times). Dropping duplicates by name within each year fixed it.
- **Names that don't match.** "J.J. Watt" in one source is "JJ Watt" in another, and suffixes like Jr. and III come and go. I standardized every name (uppercase, no punctuation, no prefixes or suffixes) and then used similarity scoring instead of exact matching.
- **Keeping every player.** The combine merge keeps all 31,847 salary and stats rows. Players with no strong combine match just have blank combine columns instead of being dropped.

## Why it matters for finance

Most of the work in quantitative finance is the same as this project: pulling data from sources that don't agree, cleaning it, and joining it without losing or duplicating records. A player's contract is priced like an asset, and this dataset makes it possible to test what actually drives that price.

## Running it

```
pip install -r requirements.txt
```

Run the scripts in order from the `code` folder. Datasets are not included in this repo; the scripts rebuild them from the original sources.

## Data sources

- NFL Combine results: nflcombineresults.com
- Salaries and contracts: Spotrac
- Player stats: [nflverse](https://github.com/nflverse/nflverse-data/releases/tag/stats_player)
