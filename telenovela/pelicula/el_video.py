#!/usr/bin/env python3
"""Genera escenas con Veo 3.1 vía la API de ElevenLabs (/v1/flows/video).
La clave la inyecta el proxy del entorno; aquí no se guarda ninguna.

Uso:
  python3 el_video.py scenes.json [ids...]   # genera las escenas (todas o las indicadas)
Cada escena: {"id","prompt","refs":[nombres en refs/],"dur":8,"model":"veo-3.1-fast-generate-001"}
"""
import base64, json, os, sys, time, urllib.request, urllib.error

API = "https://api.elevenlabs.io"
HERE = os.path.dirname(os.path.abspath(__file__))
HEAD = {"Content-Type": "application/json", "xi-api-key": "proxy-injected"}
NEG = ("text, captions, subtitles, watermark, logo, cartoon, deformed hands, extra fingers, "
       "extra people, adult faces, kissing, music lyrics, narrator voice-over")


def req(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(API + path, data=data, headers=HEAD, method=method)
    try:
        with urllib.request.urlopen(r, timeout=120) as f:
            return json.loads(f.read())
    except urllib.error.HTTPError as e:
        return {"_error": e.code, "_body": e.read().decode()[:1500]}


def credits_used():
    s = req("GET", "/v1/user/subscription")
    return s.get("character_count")


def img_ref(name):
    p = f"{HERE}/refs/{name}.jpg"
    return {"type": "inline_base64", "content_base64": base64.b64encode(open(p, "rb").read()).decode(),
            "mime_type": "image/jpeg"}


def start(sc):
    body = {"model_id": sc.get("model", "veo-3.1-fast-generate-001"), "prompt": sc["prompt"],
            "negative_prompt": NEG, "duration_secs": sc.get("dur", 8), "aspect_ratio": sc.get("ar", "16:9"),
            "resolution": sc.get("res", "1080p"), "generate_audio": True, "enhance_prompt": False}
    if sc.get("refs"):
        body["images"] = [{"image": img_ref(n), "role": "subject"} for n in sc["refs"][:3]]
        body["duration_secs"] = 8
    return req("POST", "/v1/flows/video", body)


def wait(gid, every=15, limit=1200):
    t0 = time.time()
    while time.time() - t0 < limit:
        g = req("GET", f"/v1/flows/video/{gid}")
        st = g.get("status")
        if st in ("completed", "failed", "error", "cancelled") or "_error" in g:
            return g
        time.sleep(every)
    return {"status": "timeout", "id": gid}


def find_url(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, str) and v.startswith("http") and (".mp4" in v or "url" in k):
                return v
            u = find_url(v)
            if u:
                return u
    if isinstance(o, list):
        for v in o:
            u = find_url(v)
            if u:
                return u
    return None


def main():
    scenes = json.load(open(sys.argv[1]))
    only = set(sys.argv[2:])
    todo = [s for s in scenes if not only or s["id"] in only]
    todo = [s for s in todo if not os.path.exists(f"{HERE}/clips/{s['id']}.mp4")]
    log = {}
    # lanza en tandas de 4 para no saturar la cola
    for i in range(0, len(todo), 4):
        batch = todo[i:i + 4]
        started = []
        for sc in batch:
            r = start(sc)
            print(sc["id"], "->", r if "_error" in r else r.get("id"), flush=True)
            if "_error" not in r:
                started.append((sc, r["id"]))
        for sc, gid in started:
            g = wait(gid)
            url = find_url(g.get("output") or g.get("outputs") or g)
            log[sc["id"]] = {"id": gid, "status": g.get("status"), "url": bool(url)}
            if g.get("status") == "completed" and url:
                urllib.request.urlretrieve(url, f"{HERE}/clips/{sc['id']}.mp4")
                print(sc["id"], "OK", flush=True)
            else:
                print(sc["id"], "FALLÓ", json.dumps(g)[:800], flush=True)
    json.dump(log, open(f"{HERE}/clips/log_{int(time.time())}.json", "w"), indent=1)


if __name__ == "__main__":
    main()
