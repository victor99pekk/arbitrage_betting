import json
import requests
from bs4 import BeautifulSoup


def get_html(url:str, write_to_file:bool=True) -> BeautifulSoup:
    response = requests.get(url)
    html = response.text

    soup = BeautifulSoup(html, "html.parser")

    if write_to_file:
        with open("betexplorer.html", "w", encoding="utf-8") as file:
            file.write(soup.prettify())
        print("HTML content saved to betexplorer.html")
    return soup

def extract_matches(soup:BeautifulSoup, write_to_file:bool=True) -> json:
    matches = []

    for match_li in soup.select('li.showHide.table-main__tournamentLiContent'):
        match = {}

        # League name (optional)
        league_li = match_li.find_previous('li', class_='table-main__tournamentNavLi')
        if league_li:
            league_name = league_li.select_one('.table-main__leaguesNames')
            match['league'] = league_name.text.strip() if league_name else None

        # Teams
        home = match_li.select_one('.table-main__participantHome .table-main__truncate')
        away = match_li.select_one('.table-main__participantAway .table-main__truncate')
        match['home'] = home.text.strip() if home else None
        match['away'] = away.text.strip() if away else None

        # Date/time/status
        status = match_li.select_one('.table-main__matchStatus, .table-main__matchHour')
        match['status'] = status.text.strip() if status else None

        # Skip matches with status FIN
        if match['status'] == "FIN":
            continue

        # Match link
        match_link_tag = match_li.select_one('a[data-live-cell="matchlink"]')
        if match_link_tag and match_link_tag.has_attr('href'):
            match['match_link'] = "https://www.betexplorer.com" + match_link_tag['href']
        else:
            match['match_link'] = None

        # Only keep required fields
        filtered_match = {
            "league": match.get("league"),
            "home": match.get("home"),
            "away": match.get("away"),
            "status": match.get("status"),
            "match_link": match.get("match_link"),
        }
        matches.append(filtered_match)
    if write_to_file:
        with open("matches.json", "w") as f:
            json.dump(matches, f, indent=2)
    print(f"Number of matches saved: {len(matches)}")
    return matches