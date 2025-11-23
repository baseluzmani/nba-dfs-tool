# src/nba_dfs/stats_client.py

import os
import time
import unicodedata
from typing import List, Dict

import requests
from dotenv import load_dotenv

load_dotenv()

BALLDONTLIE_API_KEY = os.getenv("BALLDONTLIE_API_KEY")
if not BALLDONTLIE_API_KEY:
    raise RuntimeError(
        "Missing BALLDONTLIE_API_KEY in environment variables or .env file."
    )

BALLDONTLIE_BASE_URL = "https://api.balldontlie.io/v1"


def _get_headers() -> Dict[str, str]:
    return {"Authorization": BALLDONTLIE_API_KEY}


def _ascii_name(name: str) -> str:
    normalized = unicodedata.normalize("NFKD", name)
    return normalized.encode("ascii", "ignore").decode("ascii")


def _raw_search(term: str, per_page: int = 10, retries: int = 3) -> List[Dict]:
    url = f"{BALLDONTLIE_BASE_URL}/players"
    params = {"search": term, "per_page": per_page}

    for attempt in range(retries):
        resp = requests.get(url, params=params, headers=_get_headers(), timeout=15)

        if resp.status_code == 429:
            retry_after = resp.headers.get("Retry-After")
            if retry_after and retry_after.isdigit():
                sleep_seconds = int(retry_after)
            else:
                sleep_seconds = 2 * (attempt + 1)
            print(
                f"  -> Hit rate limit on term '{term}', sleeping {sleep_seconds} seconds..."
            )
            time.sleep(sleep_seconds)
            continue

        resp.raise_for_status()
        data = resp.json()
        return data.get("data", [])

    print(f"  -> Failed to fetch term '{term}' after {retries} attempts (rate limit).")
    return []


def search_players_by_name(name: str, per_page: int = 10) -> List[Dict]:
    """
    Strategy:
      1) full original name
      2) full ASCII name
      3) ASCII last name
      4) ASCII first name
    """
    search_terms: List[str] = []

    search_terms.append(name)

    ascii_full = _ascii_name(name)
    if ascii_full and ascii_full not in search_terms:
        search_terms.append(ascii_full)

    base = ascii_full if ascii_full else name
    parts = base.split()
    if len(parts) >= 2:
        first = parts[0]
        last = parts[-1]
        if last and last not in search_terms:
            search_terms.append(last)
        if first and first not in search_terms:
            search_terms.append(first)

    for term in search_terms:
        candidates = _raw_search(term, per_page=per_page)
        if candidates:
            return candidates

    return []
