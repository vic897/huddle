import psycopg2

conn = psycopg2.connect(host="127.0.0.1", port=5432, dbname="huddle", user="postgres", password="123456789")
cur = conn.cursor()
cur.execute("SELECT id, title, poster_id FROM project_posts LIMIT 5;")
for r in cur.fetchall():
    print("Post:", r)

cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name = 'collaborations';")
print("collaborations cols:", [c[0] for c in cur.fetchall()])
cur.execute("SELECT * FROM collaborations LIMIT 5;")
for r in cur.fetchall():
    print("Collab:", r)
conn.close()
