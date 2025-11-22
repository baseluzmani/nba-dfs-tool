# src/nba_dfs/transforms.py

from typing import List, Dict
import pandas as pd


def players_json_to_table(raw_data: dict) -> pd.DataFrame:
    """
    Convert Yahoo raw players JSON into a clean pandas DataFrame.
    """

    players = raw_data.get("players", {}).get("result", [])

    rows: List[Dict] = []

    for p in players:
        name = p.get("name")
        position = p.get("position")
        team = p.get("team")
        away = p.get("awayTeam")
        home = p.get("homeTeam")
        game_start = p.get("gameStartTime")
        fppg = p.get("fppg")
        salary = p.get("salary")

        # Opponent & game string
        if team == home:
            opponent = away
            game_str = f"{away} @ {home}"
        elif team == away:
            opponent = home
            game_str = f"{away} @ {home}"
        else:
            opponent = None
            game_str = f"{away} @ {home}"

        rows.append(
            {
                "player_name": name,
                "position": position,
                "team": team,
                "opponent": opponent,
                "game": game_str,
                "game_start_time": game_start,
                "fppg": fppg,
                "salary": salary,
            }
        )

    df = pd.DataFrame(rows)

    # Sort by salary (high → low) then name
    df = df.sort_values(["salary", "player_name"], ascending=[False, True]).reset_index(
        drop=True
    )

    return df
