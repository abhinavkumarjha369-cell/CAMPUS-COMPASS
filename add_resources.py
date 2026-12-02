
from database import get_connection

new_resources = [
    (
        "Administrative Office",
        "Services",
        "A point of contact for administrative enquiries.",
        "Campus location to be verified"
    ),
    (
        "Auditorium",
        "Facilities",
        "A venue for presentations and college gatherings.",
        "Campus location to be verified"
    )
]

with get_connection() as connection:
    for resource in new_resources:
        exists = connection.execute(
            "SELECT 1 FROM resources WHERE name = ?",
            (resource[0],)
        ).fetchone()

        if not exists:
            connection.execute(
                """
                INSERT INTO resources
                    (name, category, description, location)
                VALUES (?, ?, ?, ?)
                """,
                resource
            )
            print(f"Added: {resource[0]}")
        else:
            print(f"Already exists: {resource[0]}")

print("Resource update complete!")
    