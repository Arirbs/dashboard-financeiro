import sqlite3
import pandas as pd
import os
import tempfile
from typing import List, Optional, Dict

# Usar um arquivo SQLite no diretório temp (fora do OneDrive para evitar conflitos de sincronização)
DB_FILE = os.path.join(tempfile.gettempdir(), "dashboard_transactions.db")

TABLE_NAME = "transactions"

CREATE_TABLE_SQL = f"""
CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    description TEXT,
    amount REAL NOT NULL,
    category TEXT,
    month_year TEXT,
    type TEXT,
    hash TEXT UNIQUE
)
"""

# Conexão singleton para reutilizar entre chamadas
_connection: sqlite3.Connection | None = None
_db_initialized: bool = False


def get_connection() -> sqlite3.Connection:
    global _connection, _db_initialized
    if _connection is None:
        _connection = sqlite3.connect(DB_FILE, check_same_thread=False, timeout=30)
        _connection.row_factory = sqlite3.Row
        _connection.execute("PRAGMA journal_mode=WAL")
        # Sempre criar tabela se não existir
        _connection.execute(CREATE_TABLE_SQL)
        _connection.commit()
        _db_initialized = True
    return _connection


def initialize_database() -> None:
    """Força inicialização do banco de dados"""
    global _db_initialized
    conn = get_connection()
    conn.execute(CREATE_TABLE_SQL)
    conn.commit()
    _db_initialized = True


# Inicializar banco de dados ao importar o módulo
try:
    initialize_database()
except Exception as e:
    print(f"Erro ao inicializar banco de dados: {e}")


def save_transactions(df: pd.DataFrame) -> Dict[str, int]:
    conn = get_connection()
    inserted = 0
    skipped = 0
    with conn:
        for _, row in df.iterrows():
            try:
                conn.execute(
                    f"INSERT INTO {TABLE_NAME} (date, description, amount, category, month_year, type, hash) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (
                        row["date"].strftime("%Y-%m-%d"),
                        row["description"],
                        float(row["amount"]),
                        row["category"],
                        row["month_year"],
                        row["type"],
                        row["hash"],
                    ),
                )
                inserted += 1
            except sqlite3.IntegrityError:
                skipped += 1
    return {"inserted": inserted, "skipped": skipped}


def build_filter_query(filters: Dict[str, Optional[str]]) -> str:
    query = f"SELECT * FROM {TABLE_NAME}"
    conditions: List[str] = []
    params: List[object] = []

    if filters.get("start_date"):
        conditions.append("date >= ?")
        params.append(filters["start_date"])
    if filters.get("end_date"):
        conditions.append("date <= ?")
        params.append(filters["end_date"])
    if filters.get("category") and filters["category"] != "Todos":
        conditions.append("category = ?")
        params.append(filters["category"])
    if filters.get("type") and filters["type"] != "Todos":
        if filters["type"] == "Receita":
            conditions.append("amount >= 0")
        elif filters["type"] == "Despesa":
            conditions.append("amount < 0")
    if filters.get("min_amount") is not None:
        conditions.append("amount >= ?")
        params.append(filters["min_amount"])
    if filters.get("max_amount") is not None:
        conditions.append("amount <= ?")
        params.append(filters["max_amount"])
    if filters.get("description"):
        conditions.append("LOWER(description) LIKE ?")
        params.append(f"%{filters['description'].lower()}%")

    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY date DESC"
    return query, params


def load_transactions(filters: Dict[str, Optional[str]] = None) -> pd.DataFrame:
    conn = get_connection()
    if filters is None:
        filters = {}
    query, params = build_filter_query(filters)
    return pd.read_sql_query(query, conn, params=params, parse_dates=["date"])


def load_all_transactions() -> pd.DataFrame:
    conn = get_connection()
    return pd.read_sql_query(f"SELECT * FROM {TABLE_NAME} ORDER BY date DESC", conn, parse_dates=["date"])
