"""Reel in Publer für TikTok einplanen: post_reel.py <video.mp4> <caption.txt> <YYYY-MM-DDTHH:MM (Berlin)>"""
import sys, json, time, subprocess, datetime, zoneinfo, urllib.request
WS = "6b15c11d448da4c3bf1e69e5"; TIKTOK = "6b15c1401c51dbb4575ee388"; API = "https://app.publer.com/api/v1"
H = {"Publer-Workspace-Id": WS}

def call(method, path, body=None):
    req = urllib.request.Request(API + path, method=method, headers={**H, "Content-Type": "application/json", "User-Agent": "curl/8.5.0", "Accept": "application/json"},
                                 data=json.dumps(body).encode() if body is not None else None)
    try: return json.load(urllib.request.urlopen(req, timeout=120))
    except urllib.error.HTTPError as e: raise SystemExit(f"{e.code} {e.read()[:800]}")

def upload(video):
    out = subprocess.run(["curl", "-s", "-X", "POST", "-H", f"Publer-Workspace-Id: {WS}", "-F", f"file=@{video};type=video/mp4",
                          "-F", "direct_upload=true", "-F", "in_library=false", API + "/media"], capture_output=True, text=True).stdout
    return json.loads(out)

def schedule(video, text, local, media=None):
    t = datetime.datetime.fromisoformat(local).replace(tzinfo=zoneinfo.ZoneInfo("Europe/Berlin")).astimezone(datetime.timezone.utc)
    m = media or upload(video)
    body = {"bulk": {"state": "scheduled", "posts": [{
        "accounts": [{"id": TIKTOK, "scheduled_at": t.strftime("%Y-%m-%dT%H:%M:%SZ"), "ai_generated": True}],
        "networks": {"tiktok": {"type": "video", "text": text,
            "media": [{"id": m["id"], "path": m["path"], "default_thumbnail": 0,
                       "thumbnails": [{"real": x["real"], "small": x["small"]} for x in m["thumbnails"]]}],
            "details": {"privacy": "PUBLIC_TO_EVERYONE", "comment": True, "duet": True, "stitch": True,
                        "promotional": False, "paid": False, "reminder": False}}}}]}}
    job = call("POST", "/posts/schedule", body)
    jid = job.get("job_id") or job.get("data", {}).get("job_id")
    for _ in range(30):
        st = call("GET", f"/job_status/{jid}")
        if st.get("status") in ("completed", "failed", "complete"): return st
        time.sleep(2)
    return st

if __name__ == "__main__":
    video, capf, when = sys.argv[1:4]
    media = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else None
    print(json.dumps(schedule(video, open(capf).read().strip(), when, media), ensure_ascii=False)[:1500])
