import psycopg2

conn = psycopg2.connect(host="127.0.0.1", port=5432, dbname="huddle", user="postgres", password="123456789")
cur = conn.cursor()
cur.execute("SELECT id, email, display_name, institution_status, email_verified FROM users LIMIT 10;")
users = cur.fetchall()
for u in users:
    print(u)

cur.execute("SELECT id, title, author_id FROM project_posts LIMIT 5;")
posts = cur.fetchall()
print("\nPosts:")
for p in posts:
    print(p)

cur.execute("SELECT id, project_post_id FROM collaborations LIMIT 5;")
collabs = cur.fetchall()
print("\nCollaborations:")
for c in collabs:
    print(c)
conn.close()
