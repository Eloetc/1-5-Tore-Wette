# BETTINGTOOL – Over 1.5 Goals Value Bet Scanner

Automatisiertes Analyse-Skript, das tägliche Fußballspiele durch 4 strikte Filter schleust und Value-Bets für den Markt **„Über 1,5 Tore"** identifiziert.

---

## Schnellstart

```bash
# Abhängigkeiten installieren
pip install -r requirements.txt

# API-Keys eintragen (s. unten)
notepad config.py

# Scanner starten
python main.py

# Mit Debug-Ausgabe (zeigt, warum Spiele verworfen wurden)
python main.py --debug

# Ohne Quoten-API (simulierte Odds zum Testen)
python main.py --dry-run
```

---

## API-Keys besorgen

### 1. API-Football (Statistiken, H2H, Form)
- Registrierung: https://rapidapi.com/api-sports/api/api-football
- Kostenloses Kontingent: **100 Anfragen/Tag**
- Key in `config.py` → `API_FOOTBALL_KEY`

### 2. The Odds API (Quoten)
- Registrierung: https://the-odds-api.com
- Kostenloses Kontingent: **500 Anfragen/Monat**
- Key in `config.py` → `ODDS_API_KEY`
- Enthält: bet365, Bwin, Unibet, Pinnacle, William Hill
- **Deutschland-Hinweis:** Diese Buchmacher sind teilweise mit deutschem Konto nutzbar (Bwin, bet365 DE haben deutsche Lizenzen). Pinnacle ist nicht von Deutschland aus zugänglich, liefert aber gute Referenzquoten.

---

## Die 4 Filter

| # | Filter | Bedingung |
|---|--------|-----------|
| 1 | **Saison-Durchschnitt** | Beide Teams ≥ 1,0 Tore/Spiel diese Saison |
| 2 | **H2H-Historie** | > 80 % der Direktduelle endeten mit ≥ 2 Toren |
| 3 | **Aktuelle Form** | Jedes Team traf in ≥ 4/5 letzten Spielen; max. 1 Shutout |
| 4 | **Value Check** | Quote besser als Break-Even (1/0,87 ≈ 1,149); positiver Edge |

---

## Deutschland & Sportwetten (rechtlicher Hinweis)

Seit dem **Glücksspielstaatsvertrag 2021 (GlüStV 2021)** ist Sportwetten in Deutschland legal, aber reguliert. Lizenzierte Anbieter, bei denen du als deutscher Staatsbürger legal wetten kannst:

- **Tipico** – Deutsche Lizenz, marktführend
- **Bwin** – Deutsche Lizenz, gute Quoten
- **bet365** – Arbeitet in Deutschland unter EU-Lizenz
- **Unibet** (Kindred Group) – Deutsche Lizenz
- **Interwetten** – Österreichischer Anbieter, in DE zugelassen

**Nicht in Deutschland zugelassen** (seit GlüStV 2021): Betfair Exchange, Pinnacle (kein deutsches Angebot).

> **Dieses Tool ist ein Analyse-Assistent. Wetten sind mit finanziellem Risiko verbunden. Bitte nur bei lizenzierten Anbietern wetten und verantwortungsvoll spielen.**

---

## Projektstruktur

```
BETTINGTOOL/
├── main.py          – Hauptprogramm & Ausgabe
├── filters.py       – Die 4 Filter-Funktionen
├── api_football.py  – API-Football Wrapper
├── api_odds.py      – The Odds API Wrapper
├── config.py        – Alle Einstellungen & API-Keys
└── requirements.txt
```
