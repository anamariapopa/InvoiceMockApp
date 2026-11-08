from __future__ import annotations

import argparse
import random
import sqlite3

from .db import DB_PATH, ensure_database

VENDORS = [
    ('VND-1001', 'Northwind Supply', 'RO', 'Active', 'Net 30'),
    ('VND-1002', 'Blue Harbor Labs', 'DE', 'Active', 'Net 15'),
    ('VND-1003', 'Vertex Textile', 'FR', 'Blocked', 'Net 60'),
    ('VND-1004', 'Pineview Logistics', 'PL', 'Active', 'Net 30'),
    ('VND-1005', 'Milan Packaging', 'IT', 'Active', 'Net 15'),
    ('VND-1006', 'Summit Stationery', 'HU', 'Active', 'Net 30'),
    ('VND-1007', 'Harborstone Foods', 'RO', 'Active', 'Net 30'),
    ('VND-1008', 'Ironpath Tools', 'DE', 'Blocked', 'Net 60'),
    ('VND-1009', 'Cobalt Office', 'PL', 'Active', 'Net 30'),
    ('VND-1010', 'Maple Trade Group', 'FR', 'Active', 'Net 15'),
    ('VND-1011', 'Westwick Media', 'RO', 'Blocked', 'Net 60'),
    ('VND-1012', 'Northern Cloud', 'DE', 'Active', 'Net 30'),
    ('VND-1013', 'Aurelian Retail', 'HU', 'Active', 'Net 15'),
    ('VND-1014', 'Old Oak Works', 'PL', 'Active', 'Net 30'),
    ('VND-1015', 'Valley Data', 'FR', 'Active', 'Net 30'),
    ('VND-1016', 'Greenfield Transit', 'RO', 'Active', 'Net 15'),
    ('VND-1017', 'Stonebridge Medical', 'DE', 'Active', 'Net 30'),
    ('VND-1018', 'Eastgate Foods', 'HU', 'Active', 'Net 60'),
    ('VND-1019', 'Redline Services', 'PL', 'Blocked', 'Net 30'),
    ('VND-1020', 'Silverline Print', 'FR', 'Active', 'Net 15'),
]

USERS = [
    ('ap.clerk', 'Clerk#2026', 'Anna Clerk', 'clerk'),
    ('ap.manager', 'Manager#2026', 'Mihai Manager', 'manager'),
]


def reset_database() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    conn.execute('PRAGMA foreign_keys = ON')
    conn.executescript('''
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
    conn.executemany(
        'INSERT INTO vendors (vendor_id, name, country, status, payment_terms) VALUES (?, ?, ?, ?, ?)',
        VENDORS,
    )
    conn.executemany(
        'INSERT INTO users (username, password, full_name, role) VALUES (?, ?, ?, ?)',
        [(u, p, n, r) for u, p, n, r in USERS],
    )

    rng = random.Random(42)
    statuses = ['Draft', 'Submitted', 'Approved', 'Rejected']
    invoice_rows: list[tuple[str, str, str, str, str, str, str, str]] = []
    item_rows: list[tuple[int, str, int, float, float]] = []

    for i in range(1, 51):
        vendor = VENDORS[(i - 1) % len(VENDORS)]
        invoice_no = f'INV-{2026}-{i:05d}'
        status = statuses[(i - 1) % len(statuses)]
        invoice_date = f'2026-11-{(i % 28) + 1:02d}'
        invoice_rows.append((invoice_no, vendor[0], invoice_date, 'EUR', vendor[4], status, f'Auto-seeded invoice {i}', '', f'CNF-2026-{i:06d}'))
        item_count = (i % 4) + 1
        for j in range(item_count):
            qty = rng.randint(1, 6)
            unit_price = round(rng.uniform(15.0, 680.0), 2)
            line_total = round(qty * unit_price, 2)
            item_rows.append((i, f'Line {j + 1}', qty, unit_price, line_total))

    conn.executemany(
        'INSERT INTO invoices (invoice_no, vendor_id, invoice_date, currency, payment_terms, status, notes, attachment, confirmation_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
        invoice_rows,
    )
    for invoice_id, desc, qty, unit_price, total in item_rows:
        conn.execute(
            'INSERT INTO invoice_items (invoice_id, description, quantity, unit_price, line_total) VALUES (?, ?, ?, ?, ?)',
            (invoice_id, desc, qty, unit_price, total),
        )

    conn.commit()
    conn.close()


def main() -> None:
    parser = argparse.ArgumentParser(description='Reset InvoiceFlow seed data.')
    parser.add_argument('--reset', action='store_true', help='Delete the existing database and reseed it.')
    args = parser.parse_args()
    if args.reset:
        reset_database()
        print(f'Seeded database at {DB_PATH}')
    else:
        if not DB_PATH.exists():
            reset_database()
            print(f'Created database at {DB_PATH}')
        else:
            print(f'Database already exists at {DB_PATH}')


if __name__ == '__main__':
    main()
