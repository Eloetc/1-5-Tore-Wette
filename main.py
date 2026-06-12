# -*- coding: utf-8 -*-
"""
BETTINGTOOL - Over 1.5 Goals Value Bet Scanner
===============================================
Ausfuehrung:
    python main.py                  (echte APIs)
    python main.py --demo           (Offline-Demo, keine Keys noetig)
    python main.py --debug          (zeigt verworfene Spiele mit Grund)
    python main.py --dry-run        (simuliert Odds, API-Football-Key noetig)
    python main.py --stake 50       (Beispielrechnung mit 50 EUR Einsatz)
"""

import sys
import argparse
import io
from datetime import date

# UTF-8 Ausgabe erzwingen (Windows-Kompatibilitaet)
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from api_football import (
    get_todays_fixtures,
    get_team_season_stats,
    get_h2h,
    get_last_fixtures,
)
from api_odds import get_over15_odds, sport_key_for_league
from filters import filter_season_avg, filter_h2h, filter_form, filter_value
from config import TARGET_LEAGUES, MAX_OUTPUT_BETS

GREEN  = "\033[92m"
YELLOW = "\033[93m"
RED    = "\033[91m"
CYAN   = "\033[96m"
BOLD   = "\033[1m"
RESET  = "\033[0m"
OK     = "[OK]"
FAIL   = "[--]"
LINE   = "=" * 60
DASH   = "-" * 60


def analyze_fixture(fixture: dict, debug: bool, dry_run: bool) -> dict | None:
    home    = fixture["teams"]["home"]
    away    = fixture["teams"]["away"]
    league  = fixture["league"]
    season  = league.get("season")
    kickoff = fixture["fixture"]["date"][:16].replace("T", " ")
    label   = f"{home['name']} vs {away['name']} ({league['name']}, {kickoff})"

    # Filter 1: Saison-Durchschnitt
    home_stats = get_team_season_stats(home["id"], league["id"], season)
    away_stats = get_team_season_stats(away["id"], league["id"], season)
    if home_stats is None or away_stats is None:
        if debug:
            print(f"  {RED}{FAIL}{RESET} {label}\n      Grund: Statistiken nicht abrufbar")
        return None

    ok, msg = filter_season_avg(home_stats, away_stats)
    if not ok:
        if debug:
            print(f"  {RED}{FAIL}{RESET} {label}\n      [F1 Saison-Avg] {msg}")
        return None
    f1_msg = msg

    # Filter 2: H2H
    h2h = get_h2h(home["id"], away["id"])
    ok, msg = filter_h2h(h2h)
    if not ok:
        if debug:
            print(f"  {RED}{FAIL}{RESET} {label}\n      [F2 H2H] {msg}")
        return None
    f2_msg = msg

    # Filter 3: Form
    home_last5 = get_last_fixtures(home["id"], last=5)
    away_last5 = get_last_fixtures(away["id"], last=5)
    ok, msg = filter_form(home_last5, away_last5, home["id"], away["id"])
    if not ok:
        if debug:
            print(f"  {RED}{FAIL}{RESET} {label}\n      [F3 Form] {msg}")
        return None
    f3_msg = msg

    # Filter 4: Quoten & Edge
    if dry_run:
        odds_data = {"bookmaker": "SIMULATION", "decimal_odds": 1.22, "implied_probability": 0.82}
    else:
        sport_key = sport_key_for_league(league["name"])
        odds_data = get_over15_odds(sport_key, home["name"], away["name"]) if sport_key else None

    ok, msg, edge_pct = filter_value(odds_data)
    if not ok:
        if debug:
            print(f"  {RED}{FAIL}{RESET} {label}\n      [F4 Value] {msg}")
        return None

    return {
        "home":      home["name"],
        "away":      away["name"],
        "league":    league["name"],
        "kickoff":   kickoff,
        "f1_msg":    f1_msg,
        "f2_msg":    f2_msg,
        "f3_msg":    f3_msg,
        "f4_msg":    msg,
        "edge_pct":  edge_pct,
        "bookmaker": odds_data["bookmaker"] if odds_data else "-",
        "decimal":   odds_data["decimal_odds"] if odds_data else 0,
    }


def print_result(result: dict, rank: int, stake: float = 10.0) -> None:
    decimal      = result["decimal"]
    edge_pct     = result["edge_pct"]
    implied_prob = 1 / decimal if decimal else 0
    true_prob    = 0.87

    gross_return = stake * decimal
    net_profit   = gross_return - stake
    expected_val = stake * (true_prob * decimal - 1)

    edge_color = GREEN if edge_pct >= 5 else YELLOW

    print(f"\n{BOLD}{CYAN}{DASH}{RESET}")
    print(f"{BOLD}  #{rank}  {result['home']} vs {result['away']}{RESET}")
    print(f"       Liga: {result['league']}  |  Anstoss: {result['kickoff']}")
    print()
    print(f"  {GREEN}{OK}{RESET} Saison-Schnitt  {result['f1_msg']}")
    print(f"  {GREEN}{OK}{RESET} H2H-Historie    {result['f2_msg']}")
    print(f"  {GREEN}{OK}{RESET} Aktuelle Form   {result['f3_msg']}")
    print()
    print(f"  {BOLD}MARKT: Over 1.5 Goals  |  Buchmacher: {result['bookmaker']}{RESET}")
    print(f"  +------------------------------------------+")
    print(f"  |  Angebotene Quote (Dezimal):  {decimal:>7.3f}       |")
    print(f"  |  Implizite Wahrsch. d. Buchs: {implied_prob:>7.1%}       |")
    print(f"  |  Wahre Wahrscheinlichkeit:    {true_prob:>7.1%}       |")
    print(f"  |                                           |")
    print(f"  |  Edge (Vorteil):     {edge_color}{BOLD}{edge_pct:>+12.1f}%{RESET}       |")
    print(f"  |                                           |")
    print(f"  |  Beispiel bei {stake:.0f} EUR Einsatz:              |")
    print(f"  |    Rueckzahlung bei Sieg:     {gross_return:>7.2f} EUR   |")
    print(f"  |    Reingewinn bei Sieg:       {net_profit:>7.2f} EUR   |")
    print(f"  |    Erwartungswert (EV):       {expected_val:>+7.2f} EUR   |")
    print(f"  +------------------------------------------+")


def run_demo(stake: float) -> None:
    print(f"{YELLOW}[DEMO-Modus - keine echten API-Keys noetig]{RESET}\n")
    demo_results = [
        {
            "home": "Bayern Muenchen", "away": "Borussia Dortmund",
            "league": "Bundesliga (Deutschland)", "kickoff": "2026-06-10 20:30",
            "f1_msg": "Heim 2.31 | Auswaerts 1.87 Tore/Spiel",
            "f2_msg": "H2H 17/20 Spiele ueber 1.5 Tore (85%)",
            "f3_msg": "Heim 5/5 mit Tor | Auswaerts 4/5 mit Tor",
            "f4_msg": "Quote 1.300 bei bwin | Implizit: 76.9% | Edge: +13.1%",
            "edge_pct": 13.1, "bookmaker": "bwin", "decimal": 1.30,
        },
        {
            "home": "Manchester City", "away": "Arsenal",
            "league": "Premier League (England)", "kickoff": "2026-06-10 18:00",
            "f1_msg": "Heim 2.05 | Auswaerts 1.92 Tore/Spiel",
            "f2_msg": "H2H 14/16 Spiele ueber 1.5 Tore (88%)",
            "f3_msg": "Heim 5/5 mit Tor | Auswaerts 5/5 mit Tor",
            "f4_msg": "Quote 1.250 bei bet365 | Implizit: 80.0% | Edge: +8.8%",
            "edge_pct": 8.8, "bookmaker": "bet365", "decimal": 1.25,
        },
    ]
    print(f"\n{BOLD}{GREEN}{LINE}")
    print(f"  {len(demo_results)} VALUE BET(S) GEFUNDEN (DEMO)")
    print(f"{LINE}{RESET}")
    for rank, result in enumerate(demo_results, 1):
        print_result(result, rank, stake=stake)
    print(f"\n{BOLD}{DASH}{RESET}")
    print(f"{YELLOW}DEMO beendet. Echte Keys in config.py eintragen und ohne --demo starten.{RESET}\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Over-1.5-Goals Value Bet Scanner")
    parser.add_argument("--debug",   action="store_true", help="Zeigt verworfene Spiele mit Grund")
    parser.add_argument("--dry-run", action="store_true", help="Simuliert Quoten (API-Football-Key noetig)")
    parser.add_argument("--demo",    action="store_true", help="Vollstaendiger Offline-Demo ohne API-Keys")
    parser.add_argument("--stake",   type=float, default=10.0,
                        help="Beispiel-Einsatz in EUR fuer Gewinn-Kalkulation (Standard: 10)")
    args = parser.parse_args()

    print(f"\n{BOLD}{LINE}")
    print(f"  BETTINGTOOL - Over 1.5 Goals Scanner")
    print(f"  Datum: {date.today().isoformat()}")
    print(f"{LINE}{RESET}\n")

    if args.demo:
        run_demo(args.stake)
        return

    print("Lade heutige Spiele ...")
    fixtures = get_todays_fixtures()
    print(f"{len(fixtures)} Kandidaten in Ziel-Ligen gefunden.\n")

    if not fixtures:
        print("Keine Spiele heute in den konfigurierten Ligen.")
        return

    if args.debug:
        print(f"{YELLOW}[DEBUG-Modus: verworfene Spiele werden angezeigt]{RESET}\n")

    results: list[dict] = []

    for i, fixture in enumerate(fixtures, 1):
        name = f"{fixture['teams']['home']['name']} vs {fixture['teams']['away']['name']}"
        print(f"  Analysiere ({i}/{len(fixtures)}): {name} ...", end="\r", flush=True)
        result = analyze_fixture(fixture, debug=args.debug, dry_run=args.dry_run)
        if result:
            results.append(result)
        if len(results) >= MAX_OUTPUT_BETS * 3:
            break

    results.sort(key=lambda r: r["edge_pct"], reverse=True)
    top = results[:MAX_OUTPUT_BETS]

    print(" " * 70)

    if not top:
        print(f"\n{YELLOW}Heute keine Spiele gefunden, die alle 4 Filter bestehen.{RESET}")
        print("\nTipps:")
        print("  - Mit --debug starten um zu sehen, welcher Filter greift")
        print("  - API-Keys in config.py pruefen")
        print("  - Frueh morgens sind oft noch wenige Spiele verfuegbar")
        return

    print(f"\n{BOLD}{GREEN}{LINE}")
    print(f"  {len(top)} VALUE BET(S) GEFUNDEN")
    print(f"{LINE}{RESET}")

    for rank, result in enumerate(top, 1):
        print_result(result, rank, stake=args.stake)

    print(f"\n{BOLD}{DASH}{RESET}")
    print(f"{YELLOW}HINWEIS: Nur bei lizenzierten Anbietern wetten (GlueStV 2021).{RESET}")
    print("Wetten sind mit finanziellem Risiko verbunden.")
    print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nAbgebrochen.")
        sys.exit(0)
    except Exception as e:
        print(f"\n{RED}Fehler: {e}{RESET}")
        print("Prüfe deine API-Keys in config.py und deine Internetverbindung.")
        sys.exit(1)
