# src/nba_dfs/transforms.py

from typing import List, Dict
import pandas as pd


def players_json_to_table(raw_data: dict) -> pd.DataFrame:
    """
    Convert Yahoo raw players JSON into a clean pandas DataFrame.

    We now:
    - keep ALL available fields from the feed (sport, playerCode, gameCode, position,
      team, salary, fppg, name, homeTeam, awayTeam, gameStartTime)
    - add two convenience fields:
        - opponent
        - game  (e.g. "LAC @ CHA")
    """

    players = raw_data.get("players", {}).get("result", [])

    rows: List[Dict] = []

    for p in players:
        # Start with all original keys/values
        row = dict(p)

        team = p.get("team")
        home = p.get("homeTeam")
        away = p.get("awayTeam")

        # Derive opponent + game string
        if team == home:
            opponent = away
            game_str = f"{away} @ {home}"
        elif team == away:
            opponent = home
            game_str = f"{away} @ {home}"
        else:
            opponent = None
            game_str = f"{away} @ {home}"

        row["opponent"] = opponent
        row["game"] = game_str

        rows.append(row)

    df = pd.DataFrame(rows)

    # Sort by salary (high → low) then name (if present)
    sort_cols = [c for c in ["salary", "name"] if c in df.columns]
    if sort_cols:
        df = df.sort_values(
            sort_cols, ascending=[False] + [True] * (len(sort_cols) - 1)
        )

    df = df.reset_index(drop=True)

    return df
