import os

fe_src = r"C:\Users\Vinay\Desktop\Huddle-Dev\huddle-frontend\src"
for root, dirs, files in os.walk(fe_src):
    for f in files:
        if "auth" in f.lower() or "token" in f.lower():
            p = os.path.join(root, f)
            print(p)
            with open(p, "r", encoding="utf-8", errors="ignore") as fp:
                print(fp.read()[:500])
