# scripts/inspect_yahoo_fields.py

import json
from nba_dfs.yahoo_client import fetch_raw_players


def main() -> None:
    raw = fetch_raw_players()
    players = raw.get("players", {}).get("result", [])

    if not players:
        print("No players found in feed.")
        return

    first = players[0]

    print(f"Total players in feed: {len(players)}")
    print()

    # ------------------------------------------
    # 1) Print top-level fields
    # ------------------------------------------
    print("Top-level fields for a player:")
    for key, value in first.items():
        print(f"- {key}: {type(value).__name__}")

    # ------------------------------------------
    # 2) Print nested structure details
    # ------------------------------------------
    print("\nNested dict/list fields (detailed):")
    for key, value in first.items():
        if isinstance(value, dict):
            print(f"\n  {key} (dict) keys:")
            for sub_key, sub_val in value.items():
                print(f"    - {sub_key}: {type(sub_val).__name__}")

        elif isinstance(value, list):
            print(f"\n  {key} (list, len={len(value)}):")
            if len(value) > 0:
                first_item = value[0]
                if isinstance(first_item, dict):
                    print(f"    First element keys:")
                    for sub_key, sub_val in first_item.items():
                        print(f"      - {sub_key}: {type(sub_val).__name__}")
                else:
                    print(f"    Example element type: {type(first_item).__name__}")

    # ------------------------------------------
    # 3) Pretty print full JSON of the first player
    # ------------------------------------------
    print("\n\n================== SAMPLE FIRST PLAYER (FULL JSON) ==================\n")
    print(json.dumps(first, indent=4))
    print("\n=====================================================================\n")


if __name__ == "__main__":
    main()
