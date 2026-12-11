
import sqlite3

# Stage 3 - Index for the participant report

database = sqlite3.connect("gala.db")

database.execute("""
CREATE INDEX IF NOT EXISTS ticket_donation_index
ON Participant(ticket_type_id, donation)
""")

database.commit()
print("Report index created!")

# Check whether SQLite uses the index for our report filters
plan = database.execute("""
EXPLAIN QUERY PLAN
SELECT name, donation
FROM Participant
WHERE ticket_type_id = ?
AND donation >= ?
AND donation <= ?
""", (1, 0, 100)).fetchall()

for row in plan:
    print(row[3])

database.close()

# Stage 3 - Transactions and isolation
# Two connections represent two users accessing the same database.

database = sqlite3.connect("gala.db")
other_database = sqlite3.connect("gala.db")

# Keep SQLite's normal isolation: no reading uncommitted changes.
database.execute("PRAGMA read_uncommitted = 0")
other_database.execute("PRAGMA read_uncommitted = 0")

ticket = database.execute("""
SELECT ticket_type_id
FROM TicketType
LIMIT 1
""").fetchone()

if ticket is not None:

    before = other_database.execute("""
        SELECT COUNT(*) FROM Participant
    """).fetchone()[0]

    database.execute("BEGIN IMMEDIATE")

    database.execute("""
        INSERT INTO Participant
        (name, email, donation, checked_in, ticket_type_id)
        VALUES (?, ?, ?, ?, ?)
    """, ("Temporary Demo", "demo@example.com", 25, 0, ticket[0]))

    first_count = database.execute("""
        SELECT COUNT(*) FROM Participant
    """).fetchone()[0]

    second_count = other_database.execute("""
        SELECT COUNT(*) FROM Participant
    """).fetchone()[0]

    print("Participants before transaction:", before)
    print("First connection sees:", first_count)
    print("Second connection sees before commit:", second_count)

    database.rollback()

    after = other_database.execute("""
        SELECT COUNT(*) FROM Participant
    """).fetchone()[0]

    print("Participants after rollback:", after)
    print("Temporary demo participant was NOT saved.")

else:
    print("No ticket types found. Run init_db.py first.")

database.close()
other_database.close()