import requests, json

headers = {"x-apisports-key": "bbd9e8532bbd0e5e38d5ac0be2db81b1"}
base = "https://v3.football.api-sports.io"

# Erstes heutiges Spiel holen
r = requests.get(f"{base}/fixtures", headers=headers, params={"date": "2026-06-10"})
fixtures = r.json().get("response", [])

# Zeige erstes Spiel (Struktur)
f = fixtures[0]
print("=== FIXTURE STRUKTUR ===")
print(f"Teams: {f['teams']['home']['name']} vs {f['teams']['away']['name']}")
print(f"League ID: {f['league']['id']}, Season: {f['league'].get('season')}")
print(f"Home Team ID: {f['teams']['home']['id']}")

# Statistiken fuer das erste Team abrufen
team_id = f["teams"]["home"]["id"]
league_id = f["league"]["id"]
season = f["league"].get("season")
print(f"\n=== STATS ANFRAGE: team={team_id}, league={league_id}, season={season} ===")
r2 = requests.get(f"{base}/teams/statistics", headers=headers,
                  params={"team": team_id, "league": league_id, "season": season})
data = r2.json()
print(f"HTTP Status: {r2.status_code}")
print(f"Errors: {data.get('errors')}")
resp = data.get("response", {})
if resp:
    goals = resp.get("goals", {})
    avg = goals.get("for", {}).get("average", {})
    print(f"Goals average: {avg}")
else:
    print("Response leer!")
    print(json.dumps(data, indent=2)[:500])

