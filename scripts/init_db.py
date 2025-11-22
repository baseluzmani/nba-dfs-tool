# scripts/init_db.py

from nba_dfs.db import init_db, get_db_path


def main() -> None:
    init_db()
    print(f"DB initialised at: {get_db_path()}")


if __name__ == "__main__":
    main()
