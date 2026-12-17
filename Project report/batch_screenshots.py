import subprocess
import os
import time

edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
shots_dir = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots"
os.makedirs(shots_dir, exist_ok=True)

targets = [
    ("Fig_7_1_Landing_Page.png", "http://localhost:3000/landing"),
    ("Fig_7_2_Registration_Login.png", "http://localhost:3000/login"),
    ("Fig_7_3_Dashboard.png", "http://localhost:3000/"),
    ("Fig_7_4_Project_Discovery.png", "http://localhost:3000/projects"),
    ("Fig_7_5_Project_Details.png", "http://localhost:3000/post/6349a5bb-32f9-495a-bafd-e5bb882f05c6"),
    ("Fig_7_6_Student_Profiles.png", "http://localhost:3000/people"),
    ("Fig_7_7_Create_Project_Post.png", "http://localhost:3000/create-post"),
    ("Fig_7_8_Matching_Interface.png", "http://localhost:3000/matched"),
    ("Fig_7_9_Collaboration_Requests.png", "http://localhost:3000/requests"),
    ("Fig_7_10_Collaborations_Workspace.png", "http://localhost:3000/collaborations"),
    ("Fig_7_11_Real_Time_Messaging.png", "http://localhost:3000/messages"),
    ("Fig_7_12_File_Sharing_Interface.png", "http://localhost:3000/collaborations/b63cd28e-0df8-4577-90aa-1f54e3711e8a/files"),
]

for fname, url in targets:
    out_path = os.path.join(shots_dir, fname)
    cmd = [
        edge_path,
        "--headless",
        "--disable-gpu",
        "--hide-scrollbars",
        "--window-size=1280,820",
        f"--screenshot={out_path}",
        url
    ]
    print(f"Capturing {fname} from {url}...")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if os.path.exists(out_path):
        print(f"  SUCCESS: {fname} ({os.path.getsize(out_path)} bytes)")
    else:
        print(f"  FAILED: {fname}")
    time.sleep(1)
