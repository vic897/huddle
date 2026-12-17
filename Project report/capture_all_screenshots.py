import subprocess
import time
import json
import urllib.request
import websocket
import base64
import os
import jwt
import datetime

edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
profile_dir = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\edge_profile"
shots_dir = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots"
os.makedirs(profile_dir, exist_ok=True)
os.makedirs(shots_dir, exist_ok=True)

# Generate JWT token for Vinay
secret = "huddle-super-secret-development-jwt-token-key-256bit-min"
now = datetime.datetime.now(datetime.timezone.utc)
payload = {
    "sub": "dacdcde1-f537-4dc2-9f21-2ea54880b9ce",
    "email": "vinaykumar_1ce24cs183@cityengineeringcollege.ac.in",
    "roles": ["ROLE_USER"],
    "iat": int(now.timestamp()),
    "exp": int((now + datetime.timedelta(days=7)).timestamp())
}
token = jwt.encode(payload, secret.encode("utf-8"), algorithm="HS256")

# Launch Edge with remote debugging port
edge_proc = subprocess.Popen([
    edge_path,
    "--headless",
    "--disable-gpu",
    "--remote-debugging-port=9222",
    "--remote-allow-origins=*",
    f"--user-data-dir={profile_dir}",
    "--window-size=1280,820",
    "about:blank"
])

print("Launched Edge on port 9222, waiting 2s...")
time.sleep(2)

msg_id = 1

def run_capture():
    global msg_id
    # Get active tab websocket url
    res = urllib.request.urlopen("http://localhost:9222/json")
    tabs = json.loads(res.read().decode())
    ws_url = tabs[0]["webSocketDebuggerUrl"]
    print("CDP WS URL:", ws_url)

    ws = websocket.create_connection(ws_url)

    def send_cdp(method, params=None):
        global msg_id
        cmd = {"id": msg_id, "method": method, "params": params or {}}
        msg_id += 1
        ws.send(json.dumps(cmd))
        while True:
            resp = json.loads(ws.recv())
            if resp.get("id") == cmd["id"]:
                return resp.get("result", {})

    send_cdp("Page.enable")
    send_cdp("Runtime.enable")

    # Set viewport
    send_cdp("Emulation.setDeviceMetricsOverride", {
        "width": 1280,
        "height": 820,
        "deviceScaleFactor": 1,
        "mobile": False
    })

    # Set token in localStorage
    send_cdp("Page.navigate", {"url": "http://localhost:3000/landing"})
    time.sleep(2)
    js_set_token = f"""
    localStorage.setItem('huddle_token', '{token}');
    localStorage.setItem('huddle_institution_status', 'VERIFIED');
    """
    send_cdp("Runtime.evaluate", {"expression": js_set_token})
    print("Token injected into localStorage!")

    pages = [
        ("Fig_7_1_Landing_Page.png", "http://localhost:3000/landing", 2),
        ("Fig_7_2_Registration_Login.png", "http://localhost:3000/login", 2),
        ("Fig_7_3_Dashboard.png", "http://localhost:3000/", 3),
        ("Fig_7_4_Student_Profiles.png", "http://localhost:3000/profile", 3),
        ("Fig_7_5_People_Directory.png", "http://localhost:3000/people", 3),
        ("Fig_7_6_Project_Discovery.png", "http://localhost:3000/projects", 3),
        ("Fig_7_7_Project_Details.png", "http://localhost:3000/post/6349a5bb-32f9-495a-bafd-e5bb882f05c6", 3),
        ("Fig_7_8_Matching_Results.png", "http://localhost:3000/matched", 3),
        ("Fig_7_9_Collaboration_Requests.png", "http://localhost:3000/requests", 3),
        ("Fig_7_10_Collaborations_List.png", "http://localhost:3000/collaborations", 3),
        ("Fig_7_11_Workspace_Messaging.png", "http://localhost:3000/collaborations/b63cd28e-0df8-4577-90aa-1f54e3711e8a", 3),
        ("Fig_7_12_File_Sharing.png", "http://localhost:3000/collaborations/b63cd28e-0df8-4577-90aa-1f54e3711e8a/files", 3),
    ]

    for fname, url, wait_sec in pages:
        print(f"Navigating to {url}...")
        send_cdp("Page.navigate", {"url": url})
        time.sleep(wait_sec)
        result = send_cdp("Page.captureScreenshot", {"format": "png"})
        img_bytes = base64.b64decode(result["data"])
        out_path = os.path.join(shots_dir, fname)
        with open(out_path, "wb") as f:
            f.write(img_bytes)
        print(f"Saved {fname} ({len(img_bytes)} bytes)")

    ws.close()

try:
    run_capture()
finally:
    edge_proc.terminate()
    print("Edge terminated.")
