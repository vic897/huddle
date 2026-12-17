import subprocess
import os

edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
out_dir = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots"
os.makedirs(out_dir, exist_ok=True)

test_shot = os.path.join(out_dir, "test_landing.png")
cmd = [
    edge_path,
    "--headless",
    "--disable-gpu",
    "--hide-scrollbars",
    f"--window-size=1280,800",
    f"--screenshot={test_shot}",
    "http://localhost:3000/landing"
]

print("Running command:", " ".join(cmd))
res = subprocess.run(cmd, capture_output=True, text=True)
print("Exit code:", res.returncode)
if os.path.exists(test_shot):
    print("Screenshot captured successfully! Size:", os.path.getsize(test_shot))
else:
    print("Screenshot failed to capture.")
