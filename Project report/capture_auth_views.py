import subprocess
import os
import time

edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
data_dir = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\edge_auth_profile"
shots_dir = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots"
os.makedirs(data_dir, exist_ok=True)
os.makedirs(shots_dir, exist_ok=True)

# First initialize session by visiting auth_helper.html
print("Initializing authenticated session...")
cmd_init = [
    edge_path,
    "--headless",
    "--disable-gpu",
    f"--user-data-dir={data_dir}",
    "http://localhost:3000/auth_helper.html?/"
]
subprocess.run(cmd_init, capture_output=True)
time.sleep(2)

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
    print(f"Capturing {fname} from {url}...")
    subprocess.run(cmd, capture_output=True)
    if os.path.exists(out_path):
        print(f"  SUCCESS: {fname} ({os.path.getsize(out_path)} bytes)")
    else:
        print(f"  FAILED: {fname}")
    time.sleep(1)

# Remove auth_helper.html when done
helper_path = r"C:\Users\Vinay\Desktop\Huddle-Dev\huddle-frontend\public\auth_helper.html"
if os.path.exists(helper_path):
    os.remove(helper_path)
    print("Cleaned up auth_helper.html from public/")
