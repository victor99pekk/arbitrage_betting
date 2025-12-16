from typing import List
from bet_finder import extract_matches, get_html
from iterate import ArbitrageBet, iterate_json


def send_message(item:ArbitrageBet):
    # try:
        # send message
    # catch
    pass


while True:

    html_code = get_html("https://www.betexplorer.com")
    matches_json = extract_matches(html_code)
    arbitrage_list: List[ArbitrageBet] = iterate_json(matches_json)

    for item in arbitrage_list:
        print(item)   



