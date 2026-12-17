import os, re

for root, dirs, files in os.walk(r"C:\Users\Vinay\Desktop\Huddle-Dev"):
    if ".git" in root or "node_modules" in root or "target" in root:
        continue
    for f in files:
        if f.endswith((".properties", ".yml", ".md", ".env", ".sh", ".ps1", ".bat")):
            p = os.path.join(root, f)
            try:
                with open(p, "r", encoding="utf-8", errors="ignore") as fp:
                    content = fp.read()
                    if "5432" in content or "DB_PASSWORD" in content:
                        for line in content.splitlines():
                            if any(k in line.lower() for k in ["password", "datasource", "5432"]):
                                print(f"{f}: {line.strip()[:100]}")
            except Exception:
                pass
