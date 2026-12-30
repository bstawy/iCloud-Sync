#!/usr/bin/env python3
"""Push the v0.5.0 merge (trial branch) to bstawy/iCloud-Sync main via Git Data API.
Two commits: main+v0.2.2 merge, then upstream v0.5.0 merge. No release dispatch."""
import base64, json, subprocess, sys, time, urllib.request
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

REPO = "bstawy/iCloud-Sync"; HOST = "api.github.com"
TRIAL = Path.home() / "workspace" / "icloud-sync-merge-trial"
STATE = TRIAL / "push-state.json"
BASE = "a0a4af6fc712a177ee4a270f03daeb272cf49bc4"
HIS = "58662abf5586f81c5eccbc662e7c4df69a1e67c9"
UP = "bb862dc99149da60e3f48e79bf63eb58cae085f4"
IDENT = {"name": "iCloud Sync sync", "email": "sync@icloud-sync.local",
         "date": "2026-12-30T11:15:00+02:00"}

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a): raise RuntimeError("redirect refused")
OPENER = urllib.request.build_opener(NoRedirect())

def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(f"https://{HOST}{path}", data=data, method=method)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    if data: req.add_header("Content-Type", "application/json")
    add_surrogate_to_request(req, "custom.github-api", allowed_hosts=[HOST])
    for attempt in range(4):
        try:
            resp = OPENER.open(req, timeout=120); break
        except urllib.error.HTTPError as e:
            if e.code < 500 or attempt == 3: raise
            time.sleep(5 * (attempt + 1))
            req = urllib.request.Request(f"https://{HOST}{path}", data=data, method=method)
            req.add_header("Accept", "application/vnd.github+json")
            req.add_header("X-GitHub-Api-Version", "2022-11-28")
            if data: req.add_header("Content-Type", "application/json")
            add_surrogate_to_request(req, "custom.github-api", allowed_hosts=[HOST])
    with resp as r:
        if r.status == 204: return {}
        raw = read_json_response(r)
    return json.loads(raw) if isinstance(raw, (str, bytes)) else raw

def git(*args): return subprocess.check_output(["git", "-C", str(TRIAL), *args], text=True)

def entries(a, b):
    out = git("diff", "--name-status", "--no-renames", "-z", f"{a}..{b}").split("\0")
    res, i = [], 0
    while i < len(out) - 1:
        status, path = out[i], out[i+1]; i += 2
        if status: res.append((status, path))
    return res

def mode_of(rev, path):
    line = git("ls-tree", rev, "--", path).strip()
    return line.split()[0] if line else "100644"

def main():
    head = call("GET", f"/repos/{REPO}/git/ref/heads/main")["object"]["sha"]
    if head != BASE:
        print(f"REFUSING: main is {head}, expected {BASE}"); return 1
    state = json.loads(STATE.read_text()) if STATE.exists() else {"blobs": {}}
    blobs = state["blobs"]
    all_entries = entries(BASE, "4ef06bd3")
    uploads = [(s, p) for s, p in all_entries if s in ("A", "M")]
    print(f"{len(uploads)} blobs to ensure, {len(blobs)} cached")
    for i, (s, p) in enumerate(uploads, 1):
        if p in blobs: continue
        data = subprocess.check_output(["git","-C",str(TRIAL),"show",f"4ef06bd3:{p}"])
        blobs[p] = call("POST", f"/repos/{REPO}/git/blobs",
                        {"content": base64.b64encode(data).decode(), "encoding": "base64"})["sha"]
        STATE.write_text(json.dumps(state))
        if i % 50 == 0: print(f"  {i}/{len(uploads)}")
        time.sleep(0.03)
    base_tree = git("rev-parse", f"{BASE}^{{tree}}").strip()
    def blob_at(rev, p):
        key = f"{rev}:{p}"
        if key not in blobs:
            data = subprocess.check_output(["git","-C",str(TRIAL),"show",key])
            blobs[key] = call("POST", f"/repos/{REPO}/git/blobs",
                {"content": base64.b64encode(data).decode(), "encoding": "base64"})["sha"]
            STATE.write_text(json.dumps(state))
        return blobs[key]
    def make_tree(a, b, base_t, expected):
        ents = [{"path": p, "mode": "100644", "type": "blob", "sha": None} if s == "D"
                else {"path": p, "mode": mode_of(b, p), "type": "blob",
                      "sha": blobs[p] if b == "4ef06bd3" and p in blobs else blob_at(b, p)}
                for s, p in entries(a, b)]
        t = call("POST", f"/repos/{REPO}/git/trees", {"base_tree": base_t, "tree": ents})
        print(f"tree {t['sha']} expected {expected}")
        if t["sha"] != expected: raise SystemExit("REFUSING: tree mismatch")
        return t["sha"]
    tree_a = make_tree(BASE, "231403cb", base_tree, "3c445d7be4c165cbfef8aa6f4e011251639b3ec3")
    commit_a = call("POST", f"/repos/{REPO}/git/commits", {
        "message": "Merge Mohamed's v0.2.2 Drive fix into main", "tree": tree_a,
        "parents": [BASE, HIS], "author": IDENT, "committer": IDENT})["sha"]
    print("commit A:", commit_a)
    tree_f = make_tree("231403cb", "4ef06bd3", tree_a, "8d2005873515048b62df15474e47e55196bf8b76")
    commit_f = call("POST", f"/repos/{REPO}/git/commits", {
        "message": "Merge upstream Skykeep v0.5.0 into iCloud Sync\n\n"
                   "Keeps Mohamed's v0.2.2 Drive fix and all iCloud Sync icons, "
                   "including per-app Android launcher icons carried as fork-only code. "
                   "Not released yet.",
        "tree": tree_f, "parents": [commit_a, UP],
        "author": IDENT, "committer": IDENT})["sha"]
    print("merge commit:", commit_f)
    call("PATCH", f"/repos/{REPO}/git/refs/heads/main", {"sha": commit_f, "force": False})
    head = call("GET", f"/repos/{REPO}/git/ref/heads/main")["object"]["sha"]
    print("main now:", head)
    return 0 if head == commit_f else 1

if __name__ == "__main__": sys.exit(main())
