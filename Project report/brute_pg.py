import psycopg2

passwords = ["123456789", "postgres", "admin", "root", "password", "1234", "12345", "123456", "Vinay", "vinay", ""]
users = ["postgres", "Vinay", "vinay"]

for u in users:
    for p in passwords:
        try:
            conn = psycopg2.connect(host="localhost", port=5432, dbname="postgres", user=u, password=p)
            print(f"SUCCESS: user={u}, pass={p}")
            conn.close()
            break
        except Exception:
            pass
