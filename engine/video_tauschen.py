"""Video in einem schon eingeplanten Publer-Post ersetzen: video_tauschen.py <post_id> <video.mp4>  (Text, Zeit, Einstellungen bleiben)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from post_reel import call, upload
pid, video = sys.argv[1:3]
m = upload(video)
if not m.get("id"): sys.exit(f"Upload fehlgeschlagen: {m}")
r = call("PUT", f"/posts/{pid}", {"post": {"media": [{"id": m["id"], "type": "video"}], "details": {"ai_generated": True}}})
print(r.get("scheduled_at"), r.get("state"), [x.get("path") for x in r.get("media", [])], (r.get("details") or {}).get("ai_generated"))
