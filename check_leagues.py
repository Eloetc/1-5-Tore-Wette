import requests
headers = {"x-apisports-key": "bbd9e8532bbd0e5e38d5ac0be2db81b1"}
r = requests.get("https://v3.football.api-sports.io/fixtures", headers=headers, params={"date": "2026-06-10"})
data = r.json()
leagues = {}
for f in data.get("response", []):
    lid = f["league"]["id"]
    name = f["league"]["name"]
    country = f["league"]["country"]
    leagues[lid] = f"{name} ({country})"
for lid, name in sorted(leagues.items()):
    print(f"  {lid}: {name}")
print(f"Gesamt: {len(data.get('response', []))} Spiele in {len(leagues)} Ligen")

