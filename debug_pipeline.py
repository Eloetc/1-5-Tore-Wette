# -*- coding: utf-8 -*- .
"""Testet ob Stats, H2H und Form korrekt geladen werden (z.B. Bayern = Team 5)."""
import requests, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from api_football import get_team_season_stats, get_h2h, get_last_fixtures

# Bayern Muenchen = 5, Borussia Dortmund = 4 bei football-data.org
print("=== Saison-Stats Bayern (ID 5, Bundesliga 2002, Season 2024) ===")
stats = get_team_season_stats(5, 2002, 2024)
if stats:
    avg = stats["goals"]["for"]["average"]["total"]
    print(f"  Tore/Spiel: {avg}")
else:
    print("  Keine Daten")

print("\n=== H2H Bayern vs Dortmund ===")
h2h = get_h2h(5, 4)
print(f"  {len(h2h)} Spiele gefunden")
if h2h:
    over15 = sum(1 for f in h2h if (f["goals"]["home"] or 0) + (f["goals"]["away"] or 0) >= 2)
    print(f"  {over15}/{len(h2h)} mit ueber 1.5 Toren ({over15/len(h2h):.0%})")

print("\n=== Letzte 5 Spiele Bayern ===")
last5 = get_last_fixtures(5, 5)
print(f"  {len(last5)} Spiele geladen")
for f in last5:
    hg = f["goals"]["home"] or 0
    ag = f["goals"]["away"] or 0
    print(f"  {hg}:{ag}")
