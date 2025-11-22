# scripts/fetch_today_players.py

from nba_dfs.yahoo_client import fetch_raw_players
from nba_dfs.transforms import players_json_to_table


def main() -> None:
    raw = fetch_raw_players()
    df = players_json_to_table(raw)

    print(df.head(15).to_string(index=False))


if __name__ == "__main__":
    main()
