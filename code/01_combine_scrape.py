"""
Step 1: NFL Combine results, 2010-2025
Scrapes nflcombineresults.com one year at a time and stacks the tables into one CSV.

Note: the site's bot protection blocked automated requests for most years, so I
copied the remaining tables by hand and used pandas to clean them into the same format.
Starter code provided in class by Dr. Barnes; I extended it to all years.
"""
import requests
from bs4 import BeautifulSoup
import pandas as pd
import time


def scrape_nfl_combine_data(url):
    """Scrape the combine table from one year's page."""
    response = requests.get(url)
    soup = BeautifulSoup(response.content, 'html.parser')

    table = soup.find('table')
    rows = table.find_all('tr')

    # First row holds the column headers
    headers = [th.get_text(strip=True) for th in rows[0].find_all(['th', 'td'])]

    data = []
    for row in rows[1:]:
        cells = row.find_all(['td', 'th'])
        row_data = [cell.get_text(strip=True) for cell in cells]
        if len(row_data) == len(headers):  # keep only complete rows
            data.append(row_data)

    return pd.DataFrame(data, columns=headers)


if __name__ == "__main__":
    years = range(2010, 2026)
    all_data = []

    for year in years:
        print(f"Scraping {year}...")
        url = f"https://nflcombineresults.com/nflcombinedata_expanded.php?year={year}&pos=&college="
        df = scrape_nfl_combine_data(url)
        df['Year'] = year
        all_data.append(df)
        print(f"  Found {len(df)} records")
        time.sleep(10)  # be polite to the site

    combined_df = pd.concat(all_data, ignore_index=True)
    combined_df.to_csv('nfl_combine_2010_2025.csv', index=False)
    print(f"\nTotal records: {len(combined_df)}")
