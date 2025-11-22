# scripts/fetch_today_players.py

from pathlib import Path
from datetime import datetime

from nba_dfs.yahoo_client import fetch_raw_players
from nba_dfs.transforms import players_json_to_table


def main() -> None:
    # 1) Fetch and transform data
    raw = fetch_raw_players()
    df = players_json_to_table(raw)

    # 2) Ensure data directory exists (outside src/, at project root)
    data_dir = Path(__file__).resolve().parent.parent / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    # 3) Build timestamped file name
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = data_dir / f"dfs_players_{timestamp}.csv"

    # 4) Save full dataset (all players) to CSV
    df.to_csv(output_path, index=False)

    # 5) Print a small confirmation
    print(f"Saved {len(df)} players to: {output_path}")
    print()
    print("Sample rows:")
    print(df.head(10).to_string(index=False))


if __name__ == "__main__":
    main()
