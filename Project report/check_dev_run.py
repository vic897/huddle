import os

for f in ["dev-run.ps1", "start.bat", "run.bat", "docker-compose.yml"]:
    p = os.path.join(r"C:\Users\Vinay\Desktop\Huddle-Dev", f)
    if os.path.exists(p):
        print(f"=== {f} ===")
        with open(p, "r", encoding="utf-8") as fp:
            print(fp.read())
