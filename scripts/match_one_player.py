# scripts/match_one_player.py

from nba_dfs.yahoo_client import fetch_raw_players
from nba_dfs.transforms import players_json_to_table
from nba_dfs.stats_client import search_players_by_name
from nba_dfs.db import init_db, upsert_player_mapping


def main() -> None:
    # Ensure DB exists
    init_db()

    # Get today's DFS players from Yahoo
    raw = fetch_raw_players()
    df = players_json_to_table(raw)

    if df.empty:
        print("No DFS players found from Yahoo.")
        return

    # Take the first player as a test
    row = df.iloc[0]
    yahoo_name = row["name"]
    yahoo_code = row["playerCode"]

    print(f"Yahoo DFS player:")
    print(f"  Name: {yahoo_name}")
    print(f"  Yahoo playerCode: {yahoo_code}")
    print()

    # Search on balldontlie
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

    # For now: if only ONE candidate returned and the name matches reasonably,
    # we auto-save the mapping. Later we can add interactive/manual confirmation.
    if len(candidates) == 1:
        c = candidates[0]
        bdl_id = c["id"]
        full_name = f"{c['first_name']} {c['last_name']}".strip()

        player_id = upsert_player_mapping(
            full_name=full_name,
            yahoo_player_code=yahoo_code,
            bdl_player_id=bdl_id,
        )

        print()
        print("Saved mapping:")
        print(f"  local player_id: {player_id}")
        print(f"  yahoo_player_code: {yahoo_code}")
        print(f"  balldontlie id: {bdl_id}")
    else:
        print()
        print("Multiple candidates found. This is where you can do manual checking.")
        print(
            "Later we can add a mechanism to choose one and store it via upsert_player_mapping()."
        )


if __name__ == "__main__":
    main()
