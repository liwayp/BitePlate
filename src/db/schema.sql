CREATE TABLE IF NOT EXISTS orders (
    order_id TEXT PRIMARY KEY,
    table_number INTEGER NOT NULL,
    staff_id TEXT NOT NULL,
    items TEXT NOT NULL,
    total REAL NOT NULL,
    created_at TIMESTAMP NOT NULL,
    confirmed INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS bills (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_number INTEGER NOT NULL UNIQUE,
    subtotal REAL NOT NULL,
    tax REAL NOT NULL,
    tip REAL NOT NULL DEFAULT 0,
    total REAL NOT NULL,
    paid INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL
);

CREATE TABLE IF NOT EXISTS bill_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bill_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price REAL NOT NULL,
    FOREIGN KEY (bill_id) REFERENCES bills(id)
);

CREATE TABLE IF NOT EXISTS reservations (
    reservation_id TEXT PRIMARY KEY,
    customer_name TEXT NOT NULL,
    table_number INTEGER NOT NULL,
    party_size INTEGER NOT NULL,
    reservation_time TIMESTAMP NOT NULL,
    notified INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL
);

CREATE TABLE IF NOT EXISTS kitchen_orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id TEXT NOT NULL,
    table_num INTEGER NOT NULL,
    items_summary TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    queued_at TIMESTAMP NOT NULL,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    staff_name TEXT NOT NULL,
    est_minutes INTEGER NOT NULL
);
