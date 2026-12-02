import sqlite3
from pathlib import Path

DATABASE = Path(__file__).with_name("campus.db")


def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_connection() as connection:

        # Create resources table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS resources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                location TEXT NOT NULL
            )
        """)

        # Create events table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                location TEXT NOT NULL
            )
        """)

        # Add a "status" column to older databases (pending / approved / rejected).
        # Existing rows become "approved" so your current data keeps showing.
        for table in ("resources", "events"):
            columns = [
                row["name"]
                for row in connection.execute(f"PRAGMA table_info({table})")
            ]
            if "status" not in columns:
                connection.execute(
                    f"ALTER TABLE {table} "
                    "ADD COLUMN status TEXT NOT NULL DEFAULT 'approved'"
                )

        # Add sample resources if the table is empty
        resource_count = connection.execute(
            "SELECT COUNT(*) FROM resources"
        ).fetchone()[0]

        if resource_count == 0:
            sample_resources = [
                (
                    "Central Library",
                    "Study",
                    "A place for studying and accessing learning resources.",
                    "Campus location to be verified"
                ),
                (
                    "Computer Laboratory",
                    "Academic",
                    "Computing facilities for practical sessions and projects.",
                    "Campus location to be verified"
                ),
                (
                    "Administrative Office",
                    "Services",
                    "A point of contact for administrative enquiries.",
                    "Campus location to be verified"
                ),
                (
                    "College Cafeteria",
                    "Facilities",
                    "Campus dining facility.",
                    "Campus location to be verified"
                ),
                (
                    "Auditorium",
                    "Facilities",
                    "A venue for presentations and college gatherings.",
                    "Campus location to be verified"
                )
            ]

            connection.executemany("""
                INSERT INTO resources
                    (name, category, description, location)
                VALUES (?, ?, ?, ?)
            """, sample_resources)

        # Add sample events if the table is empty
        event_count = connection.execute(
            "SELECT COUNT(*) FROM events"
        ).fetchone()[0]

        if event_count == 0:
            sample_events = [
                (
                    "Coding Workshop",
                    "Workshop",
                    "A sample workshop for practicing programming skills.",
                    "Venue to be confirmed"
                ),
                (
                    "Project Exhibition",
                    "Competition",
                    "A sample event for showcasing student projects.",
                    "Venue to be confirmed"
                ),
                (
                    "Technical Seminar",
                    "Seminar",
                    "A sample seminar about technology and engineering.",
                    "Venue to be confirmed"
                ),
                (
                    "Cultural Activities",
                    "Cultural",
                    "A sample listing for cultural activities.",
                    "Venue to be confirmed"
                )
            ]

            connection.executemany("""
                INSERT INTO events
                    (name, category, description, location)
                VALUES (?, ?, ?, ?)
            """, sample_events)


if __name__ == "__main__":
    init_db()
    print(f"Database initialized: {DATABASE}")