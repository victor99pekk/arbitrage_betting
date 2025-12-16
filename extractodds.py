# extractodds.py
from typing import List, Dict, Optional
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver import ChromeOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
import time, random

def _new_driver() -> webdriver.Chrome:
    opts = ChromeOptions()
    opts.add_argument("--headless=new")
    opts.add_argument("--window-size=1400,1000")  # force desktop layout
    opts.add_argument("--disable-blink-features=AutomationControlled")
    opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    opts.add_experimental_option("useAutomationExtension", False)
    opts.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36")
    opts.set_capability("pageLoadStrategy", "eager")
    return webdriver.Chrome(options=opts)

def _accept_cookies_if_present(driver):
    try:
        WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.ID, "onetrust-accept-btn-handler"))
        ).click()
        time.sleep(0.2)
    except Exception:
        pass

def _open_odds_tab(driver):
    # Try a few likely selectors
    for sel in [
        "a[data-testid='tab-odds']",
        "a[href*='odds']",
        "li a.odds",
    ]:
        try:
            el = driver.find_element(By.CSS_SELECTOR, sel)
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
            el.click()
            return
        except Exception:
            continue
    # If we didn't find a tab, we might already be on Odds—just continue.

def _wait_for_odds_or_noodds(driver, timeout=25) -> bool:
    wait = WebDriverWait(driver, timeout, poll_frequency=0.4)
    try:
        elem = wait.until(EC.any_of(
            EC.presence_of_element_located((By.CSS_SELECTOR, "#odds-content-2 table.oddsComparison__table")),
            EC.presence_of_element_located((By.XPATH, "//*[contains(., \"Unfortunately there aren't any active bookmakers\")]")),
        ))
        return elem.tag_name.lower() == "table"
    except TimeoutException:
        # last-chance cheap peek
        if "Unfortunately there aren" in driver.page_source:
            return False
        raise

def extract_odds_from_html(html: str) -> List[Dict[str, object]]:
    soup = BeautifulSoup(html, "html.parser")
    table = soup.select_one("#odds-content-2 table.oddsComparison__table")
    if not table:
        return []  # no table rendered

    # Map header positions dynamically (look for 1 / X / 2)
    headers = [th.get_text(strip=True) for th in table.select("thead th")]
    try:
        i_home = headers.index("1")
        i_draw = headers.index("X")
        i_away = headers.index("2")
    except ValueError:
        return []

    rows = []
    for tr in table.select("tbody tr"):
        # bookmaker name can be in a logo link or first column text
        name = None
        a = tr.select_one("a.in-bookmaker-logo-link")
        if a:
            name = a.get_text(" ", strip=True)
        if not name:
            tds0 = tr.find("td")
            if tds0:
                name = tds0.get_text(" ", strip=True)
        if not name:
            continue

        tds = tr.find_all("td")
        if max(i_home, i_draw, i_away) >= len(tds):
            continue

        def parse(td):
            txt = td.get_text(strip=True)
            try:
                return float(txt)
            except Exception:
                return None

        o1, ox, o2 = parse(tds[i_home]), parse(tds[i_draw]), parse(tds[i_away])
        if None in (o1, ox, o2):
            continue

        rows.append({"bookmaker": name, "home": o1, "draw": ox, "away": o2})
    return rows

def get_odds_map(url: str) -> Optional[List[Dict[str, object]]]:
    driver = _new_driver()
    try:
        driver.get(url)
        _accept_cookies_if_present(driver)
        _open_odds_tab(driver)
        time.sleep(random.uniform(0.6, 1.2))  # jitter helps avoid throttling
        has_table = _wait_for_odds_or_noodds(driver, timeout=25)
        html = driver.page_source
        with open("sel.html", "w", encoding="utf-8") as f:
            f.write(html)
        if not has_table:
            return None  # no active bookmakers
        odds = extract_odds_from_html(html)
        return odds if odds else None
    finally:
        driver.quit()
