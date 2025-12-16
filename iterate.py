import json
from typing import Dict, List
from extractodds import get_odds_map



def create_arbitrage_bet(match, odds_list: List[Dict[str, str]]) -> 'ArbitrageBet':

    max_home, max_away, max_draw = ("", 0.0), ("", 0.0), ("", 0.0)
    bookmaker_odds = {
        "home": max_home,
        "away": max_away,
        "draw": max_draw,
    }

    for item in odds_list:
        bookmaker = item.get("bookmaker")
        home_odds = item.get("home", 0.0)
        draw_odds = item.get("draw", 0.0)
        away_odds = item.get("away", 0.0)

        if home_odds > max_home[1]:
            max_home = (bookmaker, home_odds)
        if draw_odds > max_draw[1]:
            max_draw = (bookmaker, draw_odds)
        if away_odds > max_away[1]:
            max_away = (bookmaker, away_odds)
    
    expected_outcome = 1 / ((1 / max_home[1]) + (1 / max_draw[1]) + (1 / max_away[1]))
    # print(expected_outcome)


    if expected_outcome > 1:
        # Create and return the ArbitrageBet instance with populated fields
        return ArbitrageBet(
            match_id       = match.get("match_link"),
            home_team      = match.get("home"),
            away_team      = match.get("away"),
            match_link     = match.get("match_link"),
            bookmaker_odds = bookmaker_odds,         # {outcome: (best_bookmaker, best_odds)}
            arbitrage_percentage = 1-expected_outcome,
            description    = match.get("description", "")
        )
    return None

class ArbitrageBet:
    """Represents an arbitrage betting opportunity with match info, odds, and bookmakers."""
    def __init__(self, 
                 match_id=None, 
                 home_team=None, 
                 away_team=None, 
                 bookmaker_odds=None,
                 arbitrage_percentage=None,
                 description=None,
                 match_link=None):
        self.match_id = match_id
        self.home_team = home_team
        self.away_team = away_team
        # Use provided odds dictionary or default to empty
        self.bookmaker_odds = bookmaker_odds if bookmaker_odds is not None else {}
        # Use provided links dictionary or default to empty
        # Arbitrage percentage (profit margin), default 0.0 if not provided
        self.arbitrage_percentage = arbitrage_percentage if arbitrage_percentage is not None else 0.0
        # Description of the arbitrage opportunity or empty if none
        self.description = description if description is not None else ""
        self.match_link = match_link if match_link is not None else ""
    
    def __str__(self):
        """String representation shows the arbitrage odds and match."""
        return self.bookmaker_odds

def iterate_json(json_list:json) -> List[ArbitrageBet]:
    arbitrage_bets = []
    max = 0.0
    for match in json_list:
        url = match.get("match_link")
        if not url:
            continue
        
        try:
            dictionary = get_odds_map(url)
            if not dictionary:
                # No table / no active bookmakers – skip
                continue

            odd = create_arbitrage_bet(match, dictionary)
            if odd is None:
                continue

            max_arb = -1e9 if max is None else max
            max = max_arb if max_arb > odd.arbitrage_percentage else odd.arbitrage_percentage
            arbitrage_bets.append(odd)

        except Exception as e:
            print(f"error with url:{url} -> {e.__class__.__name__}: {e}")



    print(f"Found {len(arbitrage_bets)} arbitrage opportunities.")
    print(f"Max arbitrage percentage: {max}")
    for bet in arbitrage_bets:
        if bet:
            print(bet)
