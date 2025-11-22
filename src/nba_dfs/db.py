# src/nba_dfs/db.py

import sqlite3
from pathlib import Path
from typing import Optional, Iterable, Dict


def get_db_path() -> Path:
    """
    Return the path to the local SQLite database file.
    DB lives in: <project_root>/data/nba_stats.sqlite
    """
    # __file__ = .../src/nba_dfs/db.py
    project_root = Path(__file__).resolve().parents[2]
    data_dir = project_root / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir / "nba_stats.sqlite"


def get_connection() -> sqlite3.Connection:
    """
    Open a connection to the SQLite database.
    """
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """
    Create tables if they do not exist.

    Tables:
    - players:
        id (PK)
        full_name
        first_name
        last_name
        yahoo_player_code   (e.g. 'nba.p.5192')
        bdl_player_id       (balldontlie player id)
        last_synced         (optional date, 'YYYY-MM-DD')

    - player_game_logs:
        id (PK)
        player_id (FK -> players.id)
        game_date ('YYYY-MM-DD')
        season (int, e.g. 2024)
        team, opponent
        minutes, pts, reb, ast, stl, blk, tov
        raw_json (optional: full raw row as JSON string)
    """
    conn = get_connection()
    cur = conn.cursor()

    # Mapping table between Yahoo + balldontlie + names
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            full_name TEXT NOT NULL,
            first_name TEXT,
            last_name TEXT,

            yahoo_player_code TEXT UNIQUE,
            bdl_player_id INTEGER UNIQUE,

            last_synced TEXT
        );
        """
    )

    # Game logs table
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS player_game_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            player_id INTEGER NOT NULL,
            game_date TEXT NOT NULL,
            season INTEGER NOT NULL,

            team TEXT,
            opponent TEXT,

            minutes REAL,
            pts REAL,
            reb REAL,
            ast REAL,
            stl REAL,
            blk REAL,
            tov REAL,

            raw_json TEXT,

            UNIQUE(player_id, game_date),
            FOREIGN KEY (player_id) REFERENCES players(id)
        );
        """
    )

    conn.commit()
    conn.close()


# -------------------------------------------------------------------
# PLAYERS HELPERS
# -------------------------------------------------------------------


def upsert_player_mapping(
    full_name: str,
    yahoo_player_code: Optional[str] = None,
    bdl_player_id: Optional[int] = None,
) -> int:
    """
    Create or update a player row based on either Yahoo code or BDL ID.
    Returns the local player_id (primary key).

    This table is your "small mapping table":
      - first_name
      - last_name
      - full_name
      - yahoo_player_code
      - bdl_player_id
    """

    # Basic split into first / last name
    parts = full_name.split()
    first_name = parts[0] if parts else None
    last_name = " ".join(parts[1:]) if len(parts) > 1 else None

    conn = get_connection()
    cur = conn.cursor()

    # 1) Try to find existing row by Yahoo code
    if yahoo_player_code:
        cur.execute(
            "SELECT id FROM players WHERE yahoo_player_code = ?",
            (yahoo_player_code,),
        )
        row = cur.fetchone()
        if row:
            player_id = row["id"]
            cur.execute(
                """
                UPDATE players
                   SET full_name = ?,
                       first_name = ?,
                       last_name = ?,
                       bdl_player_id = COALESCE(?, bdl_player_id)
                 WHERE id = ?;
                """,
                (full_name, first_name, last_name, bdl_player_id, player_id),
            )
            conn.commit()
            conn.close()
            return int(player_id)

    # 2) Try to find existing row by BDL id
    if bdl_player_id is not None:
        cur.execute(
            "SELECT id FROM players WHERE bdl_player_id = ?",
            (bdl_player_id,),
        )
        row = cur.fetchone()
        if row:
            player_id = row["id"]
            cur.exec
