"""
Step 2: NFL player salaries and contracts from Spotrac, 2011-2030
Scrapes 12 money categories for every year (12 x 20 = 240 pages), merges the
categories by player name, and stacks the years into one panel dataset
(one row per player per year).
"""
import requests
from bs4 import BeautifulSoup
import pandas as pd


def scrape_nfl_category(url, category_name):
    """Scrape one Spotrac ranking page (one category, one year)."""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.content, 'html.parser')

    names = soup.select(".pe-3 .link .link")
    values = soup.select(".col-md-8 .pe-3 .medium")
    team_position = soup.select(".pe-3 .d-block")

    players_data = []
    for i in range(len(names)):
        name = names[i].get_text(strip=True)
        value = values[i].get_text(strip=True) if i < len(values) else ""
        team_pos = team_position[i].get_text(strip=True) if i < len(team_position) else ""
        if name:
            players_data.append({
                'Name': name,
                'Team_Position': team_pos,
                category_name: value
            })

    return pd.DataFrame(players_data)


if __name__ == "__main__":
    categories = {
        'Cap Hit': 'cap_total',
        'Total Cash': 'cash_total',
        'Base Salary': 'cap_base',
        'Contract Length': 'contract_length',
        'Contract Value': 'contract_value',
        'Contract Average': 'contract_average',
        'Signing Bonus': 'contract_signing_bonus',
        'AAV% of Cap': 'contract_average_league_cap_pct',
        'Total Guaranteed': 'contract_guaranteed',
        'GTD at Signing': 'contract_initial_guaranteed',
        '2-Year Cash': 'contract_2year_cash',
        '3-Year Cash': 'contract_3year_cash'
    }

    all_years_data = []

    for year in range(2011, 2031):
        print(f"\n=== Year {year} ===")
        merged_df = None

        for category_name, sort_param in categories.items():
            url = f'https://www.spotrac.com/nfl/rankings/player/_/year/{year}/sort/{sort_param}'
            try:
                df = scrape_nfl_category(url, category_name)
                if df.empty:
                    continue
                if merged_df is None:
                    merged_df = df
                else:
                    merged_df = merged_df.merge(df[['Name', category_name]], on='Name', how='outer')
            except Exception as e:
                print(f"  Error on {category_name}: {e}")

        if merged_df is not None:
            # Each ranking page lists players in a different order, so the
            # merge can create repeats. Keep one row per player per year.
            merged_df = merged_df.drop_duplicates(subset='Name', keep='first')
            merged_df['Year'] = year
            all_years_data.append(merged_df)
            print(f"  {len(merged_df)} unique players")

    final_df = pd.concat(all_years_data, ignore_index=True)
    final_df = final_df.sort_values(by=['Name', 'Year'])
    cols = ['Year', 'Name', 'Team_Position'] + [c for c in final_df.columns if c not in ['Year', 'Name', 'Team_Position']]
    final_df = final_df[cols]

    final_df.to_csv('nfl_panel_data_2011_2030.csv', index=False)
    print(f"\nSaved {len(final_df)} rows to nfl_panel_data_2011_2030.csv")
