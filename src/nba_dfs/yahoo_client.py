# src/nba_dfs/yahoo_client.py

import requests
from .config import YAHOO_DFS_PLAYERS_URL


def fetch_raw_players() -> dict:
    """
    Fetch raw DFS player list from Yahoo.
    Returns raw JSON as dict.
    """
    response = requests.get(YAHOO_DFS_PLAYERS_URL, timeout=15)
    response.raise_for_status()
    return response.json()
