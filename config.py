# -*- coding: utf-8 -*-
# ==============================================================================
# KONFIGURATION
# ==============================================================================


# --- football-data.org ---
# Kostenloser Plan: aktuelle Saisons, Top-5-Ligen + mehr
# Registrierung: https://www.football-data.org/client/register
# Key kommt sofort per E-Mail
API_FOOTBALL_KEY  = "09cd730c835346c197e95c1b11033d0c"
API_FOOTBALL_HOST = "api.football-data.org"   # nicht mehr benoetigt, nur fuer Kompatibilitaet

# --- The Odds API ---
ODDS_API_KEY = "14ce1f9f3ec520dd641ff4d650fdf4da"

# --- Filter-Parameter ---
MIN_SEASON_GOALS_PER_GAME  = 1.0
H2H_MIN_OVER15_RATE        = 0.80
H2H_MIN_GAMES              = 5
FORM_MIN_SCORED_IN_LAST5   = 4
FORM_MAX_SHUTOUTS_IN_LAST5 = 1
TRUE_WIN_PROBABILITY       = 0.87
BREAK_EVEN_DECIMAL_ODDS    = 1 / TRUE_WIN_PROBABILITY   # ~1.149

# --- Ligen (football-data.org Competition IDs) ---
TARGET_LEAGUES = {
    2021: "Premier League (England)",
    2002: "Bundesliga (Deutschland)",
    2014: "La Liga (Spanien)",
    2019: "Serie A (Italien)",
    2015: "Ligue 1 (Frankreich)",
    2003: "Eredivisie (Niederlande)",
    2017: "Primeira Liga (Portugal)",
    2001: "Champions League",
}

CURRENT_SEASON = 2025   # Saisonstart-Jahr (2025 = Saison 2025/26)

# --- Output ---
MAX_OUTPUT_BETS  = 3
MIN_EDGE_PERCENT = 0.0
