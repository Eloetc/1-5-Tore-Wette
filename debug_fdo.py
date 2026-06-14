"""Testet football-data.org mit einem temporaeren Free-Key."""
import requests

# Temporaerer Test-Key (ersetzen mit echtem Key von football-data.org)
KEY = "TEST"
BASE = "https://api.football-data.org/v4"
headers = {"X-Auth-Token": KEY}

# Verfuegbare Competitions pruefen
r = requests.get(f"{BASE}/competitions", headers=headers)
print(f"Status: {r.status_code}")
if r.status_code == 200:
    for c in r.json().get("competitions", []):
        print(f"  {c['id']:5}  {c['code']:6}  {c['name']} ({c['area']['name']})")

