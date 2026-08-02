from datetime import datetime, timedelta
from .db import get_connection


def get_last_transaction_for_card(cc_num_hash: str):
    """Retourne la dernière transaction connue de cette carte, ou None si première transaction."""
    conn = get_connection()
    row = conn.execute(
        """SELECT * FROM transactions_history
           WHERE cc_num_hash = ?
           ORDER BY timestamp DESC, id DESC LIMIT 1""",
        (cc_num_hash,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def count_terminal_transactions_24h(terminal_id: str, current_timestamp: datetime):
    """Compte les transactions du même terminal sur les 24h précédant l'horodatage courant."""
    window_start = current_timestamp - timedelta(hours=24)
    conn = get_connection()
    row = conn.execute(
        """SELECT COUNT(*) as freq FROM transactions_history
           WHERE terminal_id = ?
           AND timestamp >= ? AND timestamp <= ?""",
        (terminal_id, window_start.isoformat(), current_timestamp.isoformat())
    ).fetchone()
    conn.close()
    return row["freq"]


def insert_prediction(data: dict):
    """Insère la transaction courante + son résultat, pour servir de référence aux prochains appels."""
    conn = get_connection()
    conn.execute(
        """INSERT INTO transactions_history
           (cc_num_hash, terminal_id, timestamp, amt, category, lat, long,
            merch_lat, merch_long, score_risque, label, seuil_utilise)
           VALUES (:cc_num_hash, :terminal_id, :timestamp, :amt, :category, :lat, :long,
                   :merch_lat, :merch_long, :score_risque, :label, :seuil_utilise)""",
        data
    )
    conn.commit()
    conn.close()


def get_history(page: int = 1, page_size: int = 20, date_filter: str = None, label_filter: int = None):
    """Historique paginé avec filtres optionnels (US-21)."""
    conn = get_connection()
    query = "SELECT * FROM transactions_history WHERE 1=1"
    params = []
    if date_filter:
        query += " AND date(timestamp) = ?"
        params.append(date_filter)
    if label_filter is not None:
        query += " AND label = ?"
        params.append(label_filter)
    query += " ORDER BY timestamp DESC LIMIT ? OFFSET ?"
    params.extend([page_size, (page - 1) * page_size])
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]