"""Configurazione condivisa per l'agente basato su Google Custom Search."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# Determina il percorso della cartella del progetto partendo da questo file
PACKAGE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = PACKAGE_DIR.parent
POSTS_DIR = PROJECT_ROOT / "posts"

# Carica automaticamente le variabili definite nel file .env alla radice
load_dotenv(PROJECT_ROOT / ".env")

# Recupera i modelli da usare per le varie fasi dell'agente
MODEL_AGENT = os.getenv("MODEL_AGENT", "gemini-2.0-pro-exp")
MODEL_TOOL = os.getenv("MODEL_TOOL", "gemini-2.0-flash-exp")
MODEL_WRITER = os.getenv("MODEL_WRITER", MODEL_AGENT)

# Configurazione API esterne
# Configurazione API esterne
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# YouTube Data API Configuration
YOUTUBE_SEARCH_API_URL = os.getenv(
    "YOUTUBE_SEARCH_API_URL",
    "https://www.googleapis.com/youtube/v3/search",
)
# Default max results for YouTube search
YOUTUBE_SEARCH_DEFAULT_MAX_RESULTS = int(os.getenv("YOUTUBE_SEARCH_MAX_RESULTS", "5"))

# OAuth configuration (per accessi autenticati su Custom Search / Gemini web UI)
GOOGLE_OAUTH_CLIENT_ID = os.getenv("GOOGLE_OAUTH_CLIENT_ID")
GOOGLE_OAUTH_CLIENT_SECRET = os.getenv("GOOGLE_OAUTH_CLIENT_SECRET")
GOOGLE_OAUTH_DOMAIN = os.getenv("GOOGLE_OAUTH_DOMAIN", "http://localhost:8000")
GOOGLE_OAUTH_CALLBACK = os.getenv(
    "GOOGLE_OAUTH_CALLBACK",
    "http://localhost:8000/oauth/google",
)
