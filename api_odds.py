"""
Wrapper für The Odds API.
Liefert aktuelle Quoten für 'Over 1.5 Goals'.
"""

import requests
from config import ODDS_API_KEY

BASE_URL = "https://api.the-odds-api.com/v4"

SPORT_KEYS = {
    "Premier League":  "soccer_epl",
    "Bundesliga":      "soccer_germany_bundesliga",
    "La Liga":         "soccer_spain_la_liga",
    "Serie A":         "soccer_italy_serie_a",
    "Ligue 1":         "soccer_france_ligue_one",
    "Eredivisie":      "soccer_netherlands_eredivisie",
    "Primeira Liga":   "soccer_portugal_primeira_liga",
    "Champions League": "soccer_uefa_champs_league",
}

GERMAN_BOOKMAKERS = ["bet365", "unibet", "bwin", "williamhill", "pinnacle"]


def _get(endpoint: str, params: dict) -> dict | list:
    params["apiKey"] = ODDS_API_KEY
    resp = requests.get(f"{BASE_URL}/{endpoint}", params=params, timeout=10)
    resp.raise_for_status()
    return resp.json()


def get_over15_odds(sport_key: str, home_team: str, away_team: str) -> dict | None:
    """
    Sucht die beste verfügbare Quote für 'Over 1.5 Goals' eines bestimmten Spiels.
    Rückgabe: {"bookmaker": str, "decimal_odds": float, "implied_probability": float}
    """
    try:
        events = _get(f"sports/{sport_key}/odds", {
            "regions":    "eu",
            "markets":    "alternate_totals,totals",
            "oddsFormat": "decimal",
            "bookmakers": ",".join(GERMAN_BOOKMAKERS),
        })
    except requests.HTTPError:
        return None

    best: dict | None = None

    for event in events:
        h = event.get("home_team", "").lower()
        a = event.get("away_team", "").lower()
        if home_team.lower() not in h and away_team.lower() not in a:
            continue

        for bookmaker in event.get("bookmakers", []):
            for market in bookmaker.get("markets", []):
                if market["key"] not in ("alternate_totals", "totals"):
                    continue
                for outcome in market.get("outcomes", []):
                    if outcome.get("name") == "Over" and outcome.get("point") == 1.5:
                        decimal = float(outcome["price"])
                        implied = 1 / decimal
                        if best is None or decimal > best["decimal_odds"]:
                            best = {
                                "bookmaker":           bookmaker["key"],
                                "decimal_odds":        decimal,
                                "implied_probability": implied,
                            }
    return best


def sport_key_for_league(league_name: str) -> str | None:
    for name, key in SPORT_KEYS.items():
        if name.lower() in league_name.lower():
            return key
    return None
