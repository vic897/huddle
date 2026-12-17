import psycopg2

conn = psycopg2.connect(host="localhost", port=5432, dbname="postgres", user="postgres", password="123456789")
cur = conn.cursor()
cur.execute("SELECT datname FROM pg_database;")
dbs = cur.fetchall()
print("Databases in postgres:", [d[0] for d in dbs])
conn.close()
