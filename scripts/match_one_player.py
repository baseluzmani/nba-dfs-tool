# scripts/match_one_player.py

from nba_dfs.yahoo_client import fetch_raw_players
from nba_dfs.transforms import players_json_to_table
from nba_dfs.stats_client import search_players_by_name
from nba_dfs.db import init_db, upsert_player_mapping


def main() -> None:
    init_db()

    raw = fetch_raw_players()
    df = players_json_to_table(raw)

    if df.empty:
        print("No DFS players found from Yahoo.")
        return

    print("First 5 DFS players from Yahoo:")
    print(df.head(5)[["name", "playerCode", "team", "position"]].to_string(index=False))
    print()

    row = df.iloc[0]
    yahoo_name = row["name"]
    yahoo_code = row["playerCode"]

    print("Selected player for matching:")
    print(f"  Name: {yahoo_name}")
    print(f"  Yahoo playerCode: {yahoo_code}")
    print()

    candidates = search_players_by_name(yahoo_name)

    if not candidates:
        print("No candidates found on balldontlie for this name.")
        return

    print("balldontlie candidates:")
    for c in candidates:
        full_name = f"{c['first_name']} {c['last_name']}".strip()
        print(
            f"  id={c['id']} | name={full_name} | position={c.get('position')} | team={c['team']['full_name']}"
        )

    chosen = candidates[0]
    bdl_id = chosen["id"]
    bdl_full_name = f"{chosen['first_name']} {chosen['last_name']}".strip()

    print()
    print("Using candidate:")
    print(f"  balldontlie id: {bdl_id}")
    print(f"  balldontlie name: {bdl_full_name}")

    player_id = upsert_player_mapping(
        full_name=bdl_full_name,
        yahoo_player_code=yahoo_code,
        bdl_player_id=bdl_id,
    )

    print()
    print("Saved mapping to DB:")
    print(f"  local player_id: {player_id}")
    print(f"  yahoo_player_code: {yahoo_code}")
    print(f"  bdl_player_id: {bdl_id}")


if __name__ == "__main__":
    main()
