import sqlite3

conn = sqlite3.connect(
    "yard_monitor.db",
    check_same_thread=False
)

cursor = conn.cursor()