"""
Die vier Strategie-Filter. Jede Funktion gibt (passed: bool, reason: str) zurück.
"""

from config import (
    MIN_SEASON_GOALS_PER_GAME,
    H2H_MIN_OVER15_RATE,
    H2H_MIN_GAMES,
    FORM_MIN_SCORED_IN_LAST5,
    FORM_MAX_SHUTOUTS_IN_LAST5,
    BREAK_EVEN_DECIMAL_ODDS,
    MIN_EDGE_PERCENT,
    TRUE_WIN_PROBABILITY,
)


def filter_season_avg(home_stats: dict, away_stats: dict) -> tuple[bool, str]:
    try:
        home_avg = float(home_stats["goals"]["for"]["average"]["total"])
        away_avg = float(away_stats["goals"]["for"]["average"]["total"])
    except (KeyError, TypeError, ValueError):
        return False, "Saison-Statistiken unvollständig"

    if home_avg < MIN_SEASON_GOALS_PER_GAME:
        return False, f"Heimteam Saison-Schnitt {home_avg:.2f} < {MIN_SEASON_GOALS_PER_GAME}"
    if away_avg < MIN_SEASON_GOALS_PER_GAME:
        return False, f"Auswärtsteam Saison-Schnitt {away_avg:.2f} < {MIN_SEASON_GOALS_PER_GAME}"

    return True, f"Heim {home_avg:.2f} | Auswärts {away_avg:.2f} Tore/Spiel"


def filter_h2h(h2h_fixtures: list[dict]) -> tuple[bool, str]:
    if len(h2h_fixtures) < H2H_MIN_GAMES:
        return False, f"Zu wenige H2H-Spiele ({len(h2h_fixtures)} < {H2H_MIN_GAMES})"

    over15_count = sum(1 for f in h2h_fixtures if _total_goals(f) >= 2)
    rate = over15_count / len(h2h_fixtures)

    if rate < H2H_MIN_OVER15_RATE:
        return False, f"H2H Über-1,5-Rate {rate:.0%} < {H2H_MIN_OVER15_RATE:.0%}"

    return True, f"H2H {over15_count}/{len(h2h_fixtures)} Spiele über 1,5 Tore ({rate:.0%})"


def filter_form(home_last5: list[dict], away_last5: list[dict],
                home_id: int, away_id: int) -> tuple[bool, str]:
    home_ok, home_msg = _check_form(home_last5, home_id, "Heim")
    if not home_ok:
        return False, home_msg

    away_ok, away_msg = _check_form(away_last5, away_id, "Auswärts")
    if not away_ok:
        return False, away_msg

    return True, f"{home_msg} | {away_msg}"


def _check_form(fixtures: list[dict], team_id: int, label: str) -> tuple[bool, str]:
    if len(fixtures) < 5:
        return False, f"{label}: Zu wenige Spiele ({len(fixtures)})"

    games_scored = sum(1 for f in fixtures[:5] if _goals_for_team(f, team_id) > 0)
    shutouts = 5 - games_scored

    if shutouts > FORM_MAX_SHUTOUTS_IN_LAST5:
        return False, f"{label}: {shutouts} Shutouts in letzten 5 Spielen (max {FORM_MAX_SHUTOUTS_IN_LAST5})"
    if games_scored < FORM_MIN_SCORED_IN_LAST5:
        return False, f"{label}: Nur {games_scored}/5 Spiele mit Tor (min {FORM_MIN_SCORED_IN_LAST5})"

    return True, f"{label} {games_scored}/5 mit Tor"


def filter_value(odds_data: dict | None) -> tuple[bool, str, float]:
    if odds_data is None:
        return False, "Keine Quoten gefunden", 0.0

    decimal = odds_data["decimal_odds"]
    implied = odds_data["implied_probability"]
    edge = (TRUE_WIN_PROBABILITY * decimal) - 1.0
    edge_pct = edge * 100

    if decimal < BREAK_EVEN_DECIMAL_ODDS:
        return False, (
            f"Quote {decimal:.3f} bei {odds_data['bookmaker']} zu niedrig "
            f"(Break-Even: {BREAK_EVEN_DECIMAL_ODDS:.3f}) | Edge: {edge_pct:+.1f}%"
        ), edge_pct

    if edge_pct < MIN_EDGE_PERCENT:
        return False, f"Edge {edge_pct:+.1f}% unter Mindest-Edge {MIN_EDGE_PERCENT:.1f}%", edge_pct

    return True, (
        f"Quote {decimal:.3f} bei {odds_data['bookmaker']} | "
        f"Implizit: {implied:.1%} | Edge: {edge_pct:+.1f}%"
    ), edge_pct


def _total_goals(fixture: dict) -> int:
    goals = fixture.get("goals", {})
    return int(goals.get("home") or 0) + int(goals.get("away") or 0)


def _goals_for_team(fixture: dict, team_id: int) -> int:
    home_id = fixture["teams"]["home"]["id"]
    goals = fixture.get("goals", {})
    return int(goals.get("home") or 0) if home_id == team_id else int(goals.get("away") or 0)
