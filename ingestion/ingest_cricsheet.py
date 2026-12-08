
import argparse
import json
import hashlib
import traceback
from pathlib import Path
from database.db import conn, init


def ingest(path):
    d = json.loads(path.read_text(encoding="utf-8"))
    info = d.get("info", {})

    mid = hashlib.sha1(
        (path.name + str(info)).encode()
    ).hexdigest()

    teams = info.get("teams", [])
    dates = info.get("dates", [])

    # Use a single connection for the entire transaction
    with conn() as c:

        # Step 1: Insert match information
        c.execute(
            """
            INSERT INTO matches (
                match_id,
                source_file,
                format,
                competition,
                season,
                match_date,
                venue,
                city,
                team1,
                team2,
                winner,
                outcome,
                raw_info
            )
            VALUES (
                %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s,
                %s, %s::jsonb, %s::jsonb
            )
            ON CONFLICT (match_id) DO NOTHING
            """,
            (
                mid,
                path.name,
                info.get("match_type", "Unknown"),
                (info.get("event") or {}).get("name"),
                str(info.get("season", "")),
                dates[0] if dates else None,
                info.get("venue"),
                info.get("city"),
                teams[0] if teams else None,
                teams[1] if len(teams) > 1 else None,
                (info.get("outcome") or {}).get("winner"),
                json.dumps(info.get("outcome", {})),
                json.dumps(info)
            )
        )

        # Step 2: Verify parent match exists
        match = c.execute(
            """
            SELECT match_id
            FROM matches
            WHERE match_id = %s
            """,
            (mid,)
        ).fetchone()

        if not match:
            raise ValueError(
                f"Match {mid} does not exist"
            )

        # Step 3: Remove previously imported deliveries
        c.execute(
            "DELETE FROM deliveries WHERE match_id = %s",
            (mid,)
        )

        rows = []

        # Step 4: Process innings and deliveries
        for inn_no, inn in enumerate(
            d.get("innings", []), 1
        ):
            batting = inn.get("team")

            bowling = next(
                (t for t in teams if t != batting),
                None
            )

            for over in inn.get("overs", []):

                for ball_no, b in enumerate(
                    over.get("deliveries", []), 1
                ):
                    ex = b.get("extras", {}) or {}
                    wk = (b.get("wickets") or [{}])[0]
                    runs = b.get("runs", {})

                    rows.append((
                        mid,
                        inn_no,
                        over.get("over", 0),
                        ball_no,
                        batting,
                        bowling,
                        b.get("batter"),
                        b.get("bowler"),
                        b.get("non_striker"),
                        runs.get("batter", 0),
                        runs.get("extras", 0),
                        runs.get("total", 0),
                        ",".join(ex.keys()) or None,
                        bool(b.get("wickets")),
                        wk.get("kind"),
                        wk.get("player_out")
                    ))

        # Step 5: Insert deliveries using the SAME connection
        if rows:

            with c.cursor() as cur:
                cur.executemany(
                    """
                    INSERT INTO deliveries (
                        match_id,
                        innings_no,
                        over_no,
                        ball_no,
                        batting_team,
                        bowling_team,
                        batter,
                        bowler,
                        non_striker,
                        batter_runs,
                        extras_runs,
                        total_runs,
                        extra_type,
                        is_wicket,
                        wicket_kind,
                        player_out
                    )
                    VALUES (
                        %s, %s, %s, %s,
                        %s, %s, %s, %s,
                        %s, %s, %s, %s,
                        %s, %s, %s, %s
                    )
                    """,
                    rows
                )

            # Step 6: Insert batter information
            c.execute(
                """
                INSERT INTO players (name)
                SELECT DISTINCT batter
                FROM deliveries
                WHERE match_id = %s
                AND batter IS NOT NULL
                ON CONFLICT DO NOTHING
                """,
                (mid,)
            )

            # Step 7: Insert bowler information
            c.execute(
                """
                INSERT INTO players (name)
                SELECT DISTINCT bowler
                FROM deliveries
                WHERE match_id = %s
                AND bowler IS NOT NULL
                ON CONFLICT DO NOTHING
                """,
                (mid,)
            )

            # Step 8: Insert non-striker information
            c.execute(
                """
                INSERT INTO players (name)
                SELECT DISTINCT non_striker
                FROM deliveries
                WHERE match_id = %s
                AND non_striker IS NOT NULL
                ON CONFLICT DO NOTHING
                """,
                (mid,)
            )

        # Step 9: Commit all operations together
        c.commit()

    return len(rows)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--path",
        required=True
    )

    args = parser.parse_args()

    init()

    input_path = Path(args.path)

    if not input_path.exists():
        raise FileNotFoundError(
            f"Path not found: {input_path}"
        )

    files = (
        [input_path]
        if input_path.is_file()
        else sorted(input_path.rglob("*.json"))
    )

    successful = 0
    failed = 0
    total_deliveries = 0

    print(f"Found {len(files)} JSON files")

    for f in files:

        try:
            count = ingest(f)

            successful += 1
            total_deliveries += count

            print(
                f"SUCCESS: {f.name} - "
                f"{count} deliveries"
            )

        except Exception as e:

            failed += 1

            print(f"FAILED: {f.name}")
            print(f"Error: {e}")

            traceback.print_exc()

    print("\n========== INGESTION SUMMARY ==========")
    print(f"Total files       : {len(files)}")
    print(f"Successful files  : {successful}")
    print(f"Failed files      : {failed}")
    print(f"Total deliveries  : {total_deliveries}")
    print("=======================================")


if __name__ == "__main__":
    main()
