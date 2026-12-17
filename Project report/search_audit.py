with open(r"C:\Users\Vinay\Desktop\Huddle-Dev\HUDDLE_TECHNICAL_AUDIT.md", "r", encoding="utf-8") as f:
    text = f.read()

import re
matches = re.findall(r"(?:postgres|password|jdbc)[^\n]*", text, re.IGNORECASE)
for m in matches[:15]:
    print(m)
