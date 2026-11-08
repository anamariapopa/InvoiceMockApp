from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from flask import g

DATA_DIR = Path(__file__).resolve().parent.parent / 'data'
DB_PATH = DATA_DIR / 'invoiceflow.db'
_SEEDING = False


def get_db() -> sqlite3.Connection:
    if 'db' not in g:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        conn.execute('PRAGMA foreign_keys = ON')
        g.db = conn
    return g.db


def ensure_database() -> None:
    global _SEEDING
    if _SEEDING:
        return

    DATA_DIR.mkdir(exist_ok=True)
    db = sqlite3.connect(DB_PATH)
    db.execute('PRAGMA foreign_keys = ON')
    db.executescript('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        full_name TEXT NOT NULL,
        role TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS vendors (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        vendor_id TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        country TEXT NOT NULL,
        status TEXT NOT NULL CHECK(status IN ('Active', 'Blocked')),
        payment_terms TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS invoices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        invoice_no TEXT UNIQUE NOT NULL,
        vendor_id TEXT NOT NULL,
        invoice_date TEXT NOT NULL,
        currency TEXT NOT NULL,
        payment_terms TEXT NOT NULL,
        status TEXT NOT NULL,
        notes TEXT,
        attachment TEXT,
        confirmation_id TEXT,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (vendor_id) REFERENCES vendors(vendor_id)
    );

    CREATE TABLE IF NOT EXISTS invoice_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        invoice_id INTEGER NOT NULL,
        description TEXT NOT NULL,
        quantity INTEGER NOT NULL,
        unit_price REAL NOT NULL,
        line_total REAL NOT NULL,
        FOREIGN KEY (invoice_id) REFERENCES invoices(id)
    );
    ''')
    db.commit()
    has_users = db.execute('SELECT 1 FROM users LIMIT 1').fetchone() is not None
    db.close()

    if not has_users:
        _SEEDING = True
        try:
            from .seed import reset_database
            reset_database()
        finally:
            _SEEDING = False


def fetch_one(query: str, params: tuple[Any, ...] = ()) -> sqlite3.Row | None:
    row = get_db().execute(query, params).fetchone()
    return row


def fetch_all(query: str, params: tuple[Any, ...] = ()) -> list[sqlite3.Row]:
    return get_db().execute(query, params).fetchall()


def user_by_username(username: str) -> sqlite3.Row | None:
    return fetch_one('SELECT * FROM users WHERE username = ?', (username,))


def vendor_by_id(vendor_id: str) -> sqlite3.Row | None:
    return fetch_one('SELECT * FROM vendors WHERE vendor_id = ?', (vendor_id,))


def active_vendors() -> list[sqlite3.Row]:
    return fetch_all('SELECT * FROM vendors WHERE status = ? ORDER BY name ASC', ('Active',))


def vendor_directory(search_term: str, page: int, per_page: int = 8) -> tuple[list[sqlite3.Row], int]:
    term = f'%{search_term.strip()}%'
    rows = fetch_all(
        '''
        SELECT * FROM vendors
        WHERE lower(name) LIKE lower(?) OR lower(vendor_id) LIKE lower(?)
        ORDER BY name ASC
        LIMIT ? OFFSET ?
        ''',
        (term, term, per_page, (page - 1) * per_page),
    )
    total = fetch_one(
        '''
        SELECT COUNT(*) AS total FROM vendors
        WHERE lower(name) LIKE lower(?) OR lower(vendor_id) LIKE lower(?)
        ''',
        (term, term),
    )['total']
    return rows, total


def invoice_list(status_filter: str, page: int, per_page: int = 10) -> tuple[list[sqlite3.Row], int]:
    params: list[Any] = []
    sql = 'SELECT * FROM invoices'
    if status_filter and status_filter != 'all':
        sql += ' WHERE status = ?'
        params.append(status_filter)
    sql += ' ORDER BY id DESC LIMIT ? OFFSET ?'
    params.extend([per_page, (page - 1) * per_page])
    rows = fetch_all(sql, tuple(params))

    total_sql = 'SELECT COUNT(*) AS total FROM invoices'
    count_params: list[Any] = []
    if status_filter and status_filter != 'all':
        total_sql += ' WHERE status = ?'
        count_params.append(status_filter)
    total = fetch_one(total_sql, tuple(count_params))['total']
    return rows, total


def invoice_summary_counts() -> dict[str, int]:
    counts = {name: 0 for name in ['Draft', 'Submitted', 'Approved', 'Rejected']}
    rows = fetch_all('SELECT status, COUNT(*) AS total FROM invoices GROUP BY status')
    for row in rows:
        counts[row['status']] = row['total']
    return counts


def get_invoice(invoice_id: int) -> sqlite3.Row | None:
    return fetch_one('SELECT * FROM invoices WHERE id = ?', (invoice_id,))


def get_invoice_items(invoice_id: int) -> list[sqlite3.Row]:
    return fetch_all('SELECT * FROM invoice_items WHERE invoice_id = ? ORDER BY id ASC', (invoice_id,))


def invoice_number_exists(invoice_no: str) -> bool:
    return fetch_one('SELECT 1 FROM invoices WHERE invoice_no = ?', (invoice_no,)) is not None


def next_confirmation_id() -> str:
    row = fetch_one('SELECT COALESCE(MAX(CAST(substr(confirmation_id, -6) AS INTEGER)), 0) AS last_no FROM invoices WHERE confirmation_id IS NOT NULL')
    last_no = row['last_no'] if row and row['last_no'] is not None else 0
    counter = int(last_no) + 1
    return f'CNF-2026-{counter:06d}'
