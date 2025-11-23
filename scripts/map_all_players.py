# scripts/map_all_players.py

import time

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

    print(f"Total DFS players from Yahoo: {len(df)}")
    print()

    mapped_count = 0
    unresolved = []

    for idx, row in df.iterrows():
        yahoo_name = row["name"]
        yahoo_code = row["playerCode"]
        yahoo_team = row["team"]
        print(
            f"[{idx+1}/{len(df)}] Processing: {yahoo_name} ({yahoo_team}, {yahoo_code})"
        )

        candidates = search_players_by_name(yahoo_name)

        if not candidates:
            print("  -> No candidates found on balldontlie")
            unresolved.append(
                {
                    "yahoo_name": yahoo_name,
                    "yahoo_code": yahoo_code,
                    "yahoo_team": yahoo_team,
                    "reason": "no_candidates",
                }
            )
            time.sleep(0.25)
            continue

        if len(candidates) == 1:
            chosen = candidates[0]
        else:
            ascii_yahoo = yahoo_name.encode("ascii", "ignore").decode("ascii").lower()
            exact_matches = []
            for c in candidates:
                full_name = f"{c['first_name']} {c['last_name']}".strip()
                ascii_full = full_name.encode("ascii", "ignore").decode("ascii").lower()
                if ascii_full == ascii_yahoo:
                    exact_matches.append(c)

            if len(exact_matches) == 1:
                chosen = exact_matches[0]
            else:
                print("  -> Multiple candidates, could not auto-resolve:")
                for c in candidates:
                    full_name = f"{c['first_name']} {c['last_name']}".strip()
                    print(
                        f"     id={c['id']} | name={full_name} | pos={c.get('position')} | team={c['team']['full_name']}"
                    )
                unresolved.append(
                    {
                        "yahoo_name": yahoo_name,
                        "yahoo_code": yahoo_code,
                        "yahoo_team": yahoo_team,
                        "reason": f"ambiguous_{len(candidates)}_candidates",
                    }
                )
                time.sleep(0.25)
                continue

        bdl_id = chosen["id"]
        chosen_full_name = f"{chosen['first_name']} {chosen['last_name']}".strip()

        player_id = upsert_player_mapping(
            full_name=chosen_full_name,
            yahoo_player_code=yahoo_code,
            bdl_player_id=bdl_id,
        )

        print(
            f"  -> Mapped: {yahoo_name} -> {chosen_full_name} (bdl_id={bdl_id}, local_id={player_id})"
        )
        mapped_count += 1

        time.sleep(0.25)

    print()
    print("Finished mapping.")
    print(f"  Successfully mapped: {mapped_count} players")
    print(f"  Unresolved (need manual check): {len(unresolved)}")

    if unresolved:
        print("\nUnresolved players (summary):")
        for u in unresolved:
            print(
                f"  {u['yahoo_name']} ({u['yahoo_team']}, {u['yahoo_code']}) -> {u['reason']}"
            )


if __name__ == "__main__":
    main()
