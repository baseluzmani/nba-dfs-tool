import os
import requests
from typing import List, Dict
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


def search_players_by_name(name: str, per_page: int = 10) -> List[Dict]:
    url = f"{BALLDONTLIE_BASE_URL}/players"
    params = {"search": name, "per_page": per_page}

    resp = requests.get(url, params=params, headers=_get_headers(), timeout=15)
    resp.raise_for_status()
    data = resp.json()
    return data.get("data", [])
