import sqlite3

database = sqlite3.connect("gala.db")

database.execute("""
CREATE TABLE IF NOT EXISTS TicketType (
    ticket_type_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
)
""")

database.execute("""
CREATE TABLE IF NOT EXISTS Participant (
    participant_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    donation REAL NOT NULL,
    checked_in INTEGER NOT NULL,
    ticket_type_id INTEGER NOT NULL,
    FOREIGN KEY (ticket_type_id) REFERENCES TicketType(ticket_type_id)
)
""")

database.execute("""
INSERT OR IGNORE INTO TicketType (name)
VALUES ('Student')
""")

database.execute("""
INSERT OR IGNORE INTO TicketType (name)
VALUES ('General')
""")

database.execute("""
INSERT OR IGNORE INTO TicketType (name)
VALUES ('VIP')
""")

database.commit()

database.close()

print("Database created!")