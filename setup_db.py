import sqlite3

conn = sqlite3.connect("yard_monitor.db")

cursor = conn.cursor()

# VEHICLES TABLE
cursor.execute("""
CREATE TABLE IF NOT EXISTS vehicles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plate_number TEXT UNIQUE,
    owner_name TEXT,
    vehicle_type TEXT
)
""")

# EVENTS TABLE
cursor.execute("""
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plate TEXT,
    direction TEXT,
    authorized BOOLEAN,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

# YARD STATUS TABLE
cursor.execute("""
CREATE TABLE IF NOT EXISTS yard_status (
    plate TEXT,
    entered_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    still_inside BOOLEAN
)
""")

# SAMPLE VEHICLES
cursor.execute("""
INSERT OR IGNORE INTO vehicles
(plate_number, owner_name, vehicle_type)

VALUES
('KL07AB1234', 'Ravi Kumar', 'Truck'),
('KL10CD5678', 'Priya Nair', 'Car')
""")

conn.commit()

print("Database setup complete")