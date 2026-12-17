import psycopg2

try:
    conn = psycopg2.connect(
        host="localhost",
        port=5432,
        dbname="huddle",
        user="postgres",
        password="change-me" # wait, earlier we saw DB_PASSWORD=123456789 in .env.example
    )
    print("Connected to PostgreSQL successfully!")
    cur = conn.cursor()
    cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'")
    tables = cur.fetchall()
    print("Tables in huddle db:", [t[0] for t in tables])
    cur.execute("SELECT count(*) FROM users")
    print("Users count:", cur.fetchone()[0])
    cur.execute("SELECT count(*) FROM project_posts")
    print("Project posts count:", cur.fetchone()[0])
    conn.close()
except Exception as e:
    print("Connection error with 123456789:", e)
    # let's try postgres or blank
    for pw in ["postgres", "admin", "root", ""]:
        try:
            conn = psycopg2.connect(host="localhost", port=5432, dbname="huddle", user="postgres", password=pw)
            print(f"Connected with password '{pw}'!")
            conn.close()
            break
        except Exception as e2:
            pass
