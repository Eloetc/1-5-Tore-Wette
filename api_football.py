# -*- coding: utf-8 -*-
"""
Wrapper fuer football-data.org v4 API (kostenlos, aktuelle Saisons).
Liefert: heutige Fixtures, Saison-Statistiken, H2H-Historie, Formkurve.

Kostenloser Plan deckt ab:
  Premier League, Bundesliga, La Liga, Serie A, Ligue 1,
  Eredivisie, Primeira Liga, Champions League
"""

import requests
from datetime import date, timedelta
from config import API_FOOTBALL_KEY, TARGET_LEAGUES, CURRENT_SEASON

BASE_URL = "https://api.football-data.org/v4"
HEADERS  = {"X-Auth-Token": API_FOOTBALL_KEY}


def _get(endpoint: str, params: dict | None = None) -> dict:
    resp = requests.get(f"{BASE_URL}/{endpoint}", headers=HEADERS,
                        params=params or {}, timeout=15)
    resp.raise_for_status()
    return resp.json()


# ---------------------------------------------------------------------------
# Heutige Fixtures
# ---------------------------------------------------------------------------

def get_todays_fixtures() -> list[dict]:
    """
    Gibt alle heutigen Fixtures der Ziel-Ligen zurueck.
    Normalisiert auf einheitliches Format fuer den Rest des Tools.
    """
    today = date.today().isoformat()
    raw = _get("matches", {"dateFrom": today, "dateTo": today})
    matches = raw.get("matches", [])

    results = []
    for m in matches:
        comp_id = m["competition"]["id"]
        if comp_id not in TARGET_LEAGUES:
            continue
        # Normalisierung auf das intern verwendete Format
        results.append({
            "fixture": {"date": m["utcDate"]},
            "league":  {
                "id":     comp_id,
                "name":   TARGET_LEAGUES[comp_id],
                "season": m.get("season", {}).get("startDate", "")[:4],
            },
            "teams": {
                "home": {"id": m["homeTeam"]["id"], "name": m["homeTeam"]["name"]},
                "away": {"id": m["awayTeam"]["id"], "name": m["awayTeam"]["name"]},
            },
            "_match_id": m["id"],
        })
    return results


# ---------------------------------------------------------------------------
# Saison-Statistiken (Tore pro Spiel berechnen)
# ---------------------------------------------------------------------------

def get_team_season_stats(team_id: int, league_id: int, season: int | None = None) -> dict | None:
    """
    Berechnet Saison-Statistiken aus den abgeschlossenen Spielen des Teams.
    Gibt ein Dict zurueck, das die gleiche Struktur wie api-sports hat:
      goals.for.average.total = Tore/Spiel
    """
    s = season if season else CURRENT_SEASON
    try:
        raw = _get(f"teams/{team_id}/matches", {
            "season":  s,
            "status":  "FINISHED",
            "limit":   40,
        })
    except requests.HTTPError:
        return None

    matches = raw.get("matches", [])
    if not matches:
        return None

    goals_for = 0
    played    = 0
    for m in matches:
        home_id = m["homeTeam"]["id"]
        score   = m.get("score", {}).get("fullTime", {})
        if score.get("home") is None:
            continue
        if home_id == team_id:
            goals_for += score["home"]
        else:
            goals_for += score["away"]
        played += 1

    if played == 0:
        return None

    avg = round(goals_for / played, 2)
    # Struktur kompatibel mit dem Filter-Code
    return {
        "goals": {
            "for": {
                "average": {"total": str(avg)}
            }
        }
    }


# ---------------------------------------------------------------------------
# Head-to-Head
# ---------------------------------------------------------------------------

def get_h2h(team1_id: int, team2_id: int, last: int = 20) -> list[dict]:
    """
    Letzte Direktbegegnungen zwischen zwei Teams.
    Laedt Matches beider Teams aus mehreren Saisons und filtert gemeinsame.
    """
    def fetch_finished(team_id: int) -> list[dict]:
        results = []
        for season in (CURRENT_SEASON, CURRENT_SEASON - 1, CURRENT_SEASON - 2):
            try:
                raw = _get(f"teams/{team_id}/matches", {
                    "season": season,
                    "status": "FINISHED",
                })
                results.extend(raw.get("matches", []))
            except requests.HTTPError:
                pass
        return results

    matches = fetch_finished(team1_id)

    h2h = []
    seen_ids = set()
    for m in matches:
        mid     = m.get("id")
        home_id = m["homeTeam"]["id"]
        away_id = m["awayTeam"]["id"]
        if team2_id not in (home_id, away_id):
            continue
        if mid in seen_ids:
            continue
        seen_ids.add(mid)
        score = m.get("score", {}).get("fullTime", {})
        h2h.append({
            "goals": {
                "home": score.get("home"),
                "away": score.get("away"),
            },
            "teams": {
                "home": {"id": home_id},
                "away": {"id": away_id},
            },
        })
        if len(h2h) >= last:
            break
    return h2h


# ---------------------------------------------------------------------------
# Letzte N Spiele (Formkurve)
# ---------------------------------------------------------------------------

def get_last_fixtures(team_id: int, last: int = 5) -> list[dict]:
    """Letzte `last` abgeschlossene Spiele eines Teams."""
    try:
        raw = _get(f"teams/{team_id}/matches", {
            "status": "FINISHED",
            "limit":  last,
        })
    except requests.HTTPError:
        return []

    result = []
    for m in raw.get("matches", []):
        score = m.get("score", {}).get("fullTime", {})
        result.append({
            "goals": {
                "home": score.get("home"),
                "away": score.get("away"),
            },
            "teams": {
                "home": {"id": m["homeTeam"]["id"]},
                "away": {"id": m["awayTeam"]["id"]},
            },
        })
    return result
