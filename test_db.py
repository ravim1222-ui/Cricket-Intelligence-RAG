
from database.db import conn
import traceback

try:
    print("Connecting to PostgreSQL...")

    with conn() as c:
        with c.cursor() as cur:

            cur.execute("SELECT version()")
            print("Database connection successful")
            print(cur.fetchone())

            cur.execute("SELECT COUNT(*) FROM matches")
            print("Total matches:", cur.fetchone()[0])

            cur.execute("SELECT COUNT(*) FROM players")
            print("Total players:", cur.fetchone()[0])

            cur.execute("SELECT COUNT(*) FROM deliveries")
            print("Total deliveries:", cur.fetchone()[0])

            cur.execute("""
                SELECT match_id, team1, team2, winner
                FROM matches
                LIMIT 5
            """)

            print("\nSample matches:")

            for row in cur.fetchall():
                print(row)

    print("\nAll database tests completed successfully.")

except Exception as e:
    print("\nDatabase test failed:", str(e))
    traceback.print_exc()
