import subprocess
import os
import time

edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
data_dir = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\edge_user_profile"
shots_dir = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots"
os.makedirs(data_dir, exist_ok=True)
os.makedirs(shots_dir, exist_ok=True)

# 1. Seed localStorage
print("Seeding localStorage...")
dummy_png = os.path.join(shots_dir, "seed.png")
cmd_seed = [
    edge_path,
    "--headless",
    "--disable-gpu",
    f"--user-data-dir={data_dir}",
    f"--screenshot={dummy_png}",
    "http://localhost:3000/seed_session.html"
]
subprocess.run(cmd_seed, timeout=15)
if os.path.exists(dummy_png):
    os.remove(dummy_png)
print("LocalStorage seeded!")

auth_targets = [
    ("Fig_7_3_Dashboard.png", "http://localhost:3000/"),
    ("Fig_7_4_Student_Profiles.png", "http://localhost:3000/profile"),
    ("Fig_7_7_Create_Project_Post.png", "http://localhost:3000/create-post"),
    ("Fig_7_8_Matching_Interface.png", "http://localhost:3000/matched"),
    ("Fig_7_9_Collaboration_Requests.png", "http://localhost:3000/requests"),
    ("Fig_7_10_Collaborations_Workspace.png", "http://localhost:3000/collaborations/b63cd28e-0df8-4577-90aa-1f54e3711e8a"),
    ("Fig_7_11_Real_Time_Messaging.png", "http://localhost:3000/messages"),
    ("Fig_7_12_File_Sharing_Interface.png", "http://localhost:3000/collaborations/b63cd28e-0df8-4577-90aa-1f54e3711e8a/files"),
]

for fname, url in auth_targets:
    out_path = os.path.join(shots_dir, fname)
    cmd = [
        edge_path,
        "--headless",
        "--disable-gpu",
        "--hide-scrollbars",
        "--window-size=1280,820",
        f"--user-data-dir={data_dir}",
        f"--screenshot={out_path}",
        url
    ]
    print(f"Capturing {fname}...")
    try:
        subprocess.run(cmd, timeout=20)
        if os.path.exists(out_path):
            print(f"  SUCCESS: {fname} ({os.path.getsize(out_path)} bytes)")
    except Exception as e:
        print(f"  ERROR {fname}: {e}")

# Clean up seed file
seed_path = r"C:\Users\Vinay\Desktop\Huddle-Dev\huddle-frontend\public\seed_session.html"
if os.path.exists(seed_path):
    os.remove(seed_path)
