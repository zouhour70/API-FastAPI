import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent.parent / "transactions.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cc_num_hash TEXT NOT NULL,
            terminal_id TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            amt REAL NOT NULL,
            category TEXT NOT NULL,
            lat REAL NOT NULL,
            long REAL NOT NULL,
            merch_lat REAL NOT NULL,
            merch_long REAL NOT NULL,
            score_risque REAL NOT NULL,
            label INTEGER NOT NULL,
            seuil_utilise REAL NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    # Index pour accélérer les requêtes d'historique par carte et par terminal
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_cc_num ON transactions_history(cc_num_hash)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_terminal ON transactions_history(terminal_id)")
    conn.commit()
    conn.close()
    print(f"Base de données initialisée : {DB_PATH}")