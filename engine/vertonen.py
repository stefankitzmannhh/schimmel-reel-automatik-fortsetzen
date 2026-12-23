"""vertonen.py 25 26 ...: nur die Stimme erzeugen (sprachspur.mp3 + timing.json). Überspringt, was schon zum Text passt."""
import sys, os, json
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import make_reel
def one(n):
    d = f"woche/{n}"; s = json.load(open(d + "/spec.json")); t = d + "/timing.json"
    said = " ".join(x["say"] for x in s["scenes"]).split()
    if os.path.exists(t) and [w[0] for sc in json.load(open(t))["scenes"] for w in sc["words"]] == said: return n, "schon da"
    return n, round(make_reel.tts(s, d)[1]["end"], 1)
with ThreadPoolExecutor(2) as ex:
    for r in ex.map(one, sys.argv[1:]): print(*r, flush=True)
