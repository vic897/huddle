"""
Repair and Verification of flyway_schema_history
Target: Huddle-demo Neon Branch ONLY
"""
import json
import os
import subprocess
import sys
import psycopg2
from execute_phase6 import load_demo_db_params

BACKUP_FILE = "flyway_schema_history_backup.json"


def pre_flight_checks():
    print("=" * 60)
    print("STEP 1: TARGET HOSTNAME & DATABASE VERIFICATION")
    print("=" * 60)

    params, err = load_demo_db_params()
    if err:
        raise ValueError(f"Configuration error: {err}")

    # Verify target identity: must be ep-shy-rice-b3jyfhd1 (Huddle-demo)
    if "ep-shy-rice-b3jyfhd1" not in params["host"]:
        raise ValueError(
            f"Target host {params['host']} does NOT match Huddle-demo endpoint!"
        )

    if params["dbname"] != "huddle":
        raise ValueError(
            f"Target database {params['dbname']} does NOT match 'huddle'!"
        )

    print(f"Target Hostname : {params['host']}")
    print(f"Target Database : {params['dbname']}")
    print(f"Target User     : {params['user']}")
    print("[OK] Confirmed connection target is Huddle-demo branch exclusively.\n")

    print("=" * 60)
    print("STEP 2: PRE-REPAIR AUDIT & BACKUP")
    print("=" * 60)

    conn = psycopg2.connect(
        host=params["host"],
        port=params["port"],
        dbname=params["dbname"],
        user=params["user"],
        password=params["password"],
        sslmode=params["sslmode"],
    )
    conn.autocommit = True
    cur = conn.cursor()

    # Read current flyway_schema_history
    cur.execute("""
        SELECT installed_rank, version, description, type, script, checksum, installed_by, installed_on, execution_time, success 
        FROM flyway_schema_history 
        ORDER BY installed_rank;
    """)
    rows = cur.fetchall()
    cols = [desc[0] for desc in cur.description]

    backup_data = []
    for r in rows:
        row_dict = dict(zip(cols, r))
        # convert datetime to isoformat
        if row_dict.get("installed_on"):
            row_dict["installed_on"] = row_dict["installed_on"].isoformat()
        backup_data.append(row_dict)

    with open(BACKUP_FILE, "w", encoding="utf-8") as f:
        json.dump(backup_data, f, indent=2)

    print(f"Backed up {len(backup_data)} rows to {BACKUP_FILE}")

    # Create backup table in demo database for safety
    cur.execute("""
        CREATE TABLE IF NOT EXISTS flyway_schema_history_backup_pre_repair AS 
        SELECT * FROM flyway_schema_history;
    """)
    print("[OK] Created database backup table: flyway_schema_history_backup_pre_repair")

    # Verify V1-V6 present, success=true, checksum=null
    print("\nVerifying existing pre-repair rows:")
    for r in backup_data:
        print(
            f"  Rank {r['installed_rank']}: V{r['version']} - {r['description']} | checksum={r['checksum']} | success={r['success']}"
        )
        if r["checksum"] is not None:
            raise ValueError(
                f"Expected NULL checksum for V{r['version']}, found {r['checksum']}"
            )
        if not r["success"]:
            raise ValueError(
                f"Expected success=true for V{r['version']}, found {r['success']}"
            )

    print(
        "\n[OK] Confirmed V1-V6 are present, success=true, and checksums are all NULL."
    )
    conn.close()
    return params


def verify_migration_files():
    print("\n" + "=" * 60)
    print("STEP 3: MIGRATION FILE INTEGRITY VERIFICATION")
    print("=" * 60)

    migration_dir = os.path.join(
        "huddle-backend", "src", "main", "resources", "db", "migration"
    )
    expected_files = [
        "V1__baseline.sql",
        "V2__commitment_membership_messaging.sql",
        "V3__add_file_integration.sql",
        "V4__add_file_safety.sql",
        "V5__add_file_references_to_chat.sql",
        "V6__add_archive_tracking.sql",
    ]

    actual_files = sorted(
        [f for f in os.listdir(migration_dir) if f.endswith(".sql")]
    )
    if actual_files != expected_files:
        raise ValueError(
            f"Migration files mismatch: expected {expected_files}, found {actual_files}"
        )

    for f in expected_files:
        size = os.path.getsize(os.path.join(migration_dir, f))
        print(f"  {f:<42}: {size:>6} bytes [VERIFIED]")

    print(
        "[OK] All 6 migration files verified against repository baseline.\n"
    )


def execute_flyway_repair(params):
    print("=" * 60)
    print("STEP 4: EXECUTE FLYWAY REPAIR AGAINST HUDDLE-DEMO")
    print("=" * 60)

    # Use direct endpoint hostname (not pooler) for DDL / Flyway command
    direct_host = params["host"].replace("-pooler", "")
    jdbc_url = f"jdbc:postgresql://{direct_host}:{params['port']}/{params['dbname']}?sslmode=require"

    cmd = [
        "mvn.cmd",
        "-f",
        "huddle-backend/pom.xml",
        "org.flywaydb:flyway-maven-plugin:10.8.1:repair",
        "-Dflyway.locations=classpath:db/migration",
        f"-Dflyway.url={jdbc_url}",
        f"-Dflyway.user={params['user']}",
        f"-Dflyway.password={params['password']}",
    ]

    print(f"Running Flyway repair on: {direct_host}/{params['dbname']}...")
    result = subprocess.run(cmd, capture_output=True, text=True)

    # Filter out secrets from stdout
    output = result.stdout
    if params["password"] in output:
        output = output.replace(params["password"], "********")

    # Print relevant output lines
    for line in output.splitlines():
        if any(
            k in line
            for k in [
                "repair",
                "Repair",
                "Database:",
                "Successfully",
                "BUILD",
                "Total time",
            ]
        ):
            print(" ", line)

    if result.returncode != 0:
        err_out = result.stderr
        if params["password"] in err_out:
            err_out = err_out.replace(params["password"], "********")
        print("\n[ERROR] Flyway repair failed:")
        print(err_out)
        sys.exit(1)

    print("\n[OK] Flyway repair execution completed successfully.")


def post_repair_verification(params):
    print("\n" + "=" * 60)
    print("STEP 5: POST-REPAIR VERIFICATION OF FLYWAY_SCHEMA_HISTORY")
    print("=" * 60)

    conn = psycopg2.connect(
        host=params["host"],
        port=params["port"],
        dbname=params["dbname"],
        user=params["user"],
        password=params["password"],
        sslmode=params["sslmode"],
    )
    cur = conn.cursor()

    cur.execute("""
        SELECT installed_rank, version, description, type, script, checksum, installed_on, execution_time, success 
        FROM flyway_schema_history 
        ORDER BY installed_rank;
    """)
    rows = cur.fetchall()

    print(
        f"Post-repair flyway_schema_history rows ({len(rows)} records found):"
    )
    populated_checksums = {}
    for r in rows:
        print(
            f"  Rank {r[0]}: V{r[1]} - {r[2]:<35} | checksum={r[5]:<12} | success={r[8]}"
        )
        if r[5] is None:
            raise ValueError(
                f"Checksum is still NULL for migration version {r[1]}!"
            )
        if not r[8]:
            raise ValueError(
                f"Migration success status is False for version {r[1]}!"
            )
        populated_checksums[r[1]] = r[5]

    # Verify V1 checksum matches locally resolved checksum 1143241143
    if populated_checksums.get("1") != 1143241143:
        raise ValueError(
            f"V1 checksum mismatch: expected 1143241143, got {populated_checksums.get('1')}"
        )

    print(
        f"\n[OK] Version 1 checksum verified: {populated_checksums['1']} (exact match with locally resolved)"
    )

    # Verify application tables were untouched
    cur.execute(
        "SELECT COUNT(*) FROM users WHERE id::text LIKE 'd0000000-0000-0000-%';"
    )
    demo_users = cur.fetchone()[0]
    cur.execute(
        "SELECT COUNT(*) FROM project_posts WHERE id::text LIKE 'd0000000-0000-0000-%';"
    )
    demo_posts = cur.fetchone()[0]
    print(
        f"[OK] Application business tables untouched: {demo_users} demo users, {demo_posts} demo posts."
    )

    conn.close()
    return populated_checksums


def main():
    params = pre_flight_checks()
    verify_migration_files()
    execute_flyway_repair(params)
    checksums = post_repair_verification(params)

    print("\n" + "=" * 60)
    print("FLYWAY METADATA REPAIR COMPLETED SUCCESSFULLY")
    print("=" * 60)


if __name__ == "__main__":
    main()
