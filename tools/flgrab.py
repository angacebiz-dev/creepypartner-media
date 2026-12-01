import sys, os, json, time, re, urllib.parse, urllib.request
WK = "/home/claude/partner/wk/"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) CreepyPartnerVideoTool/1.0"}
LIC = {4: "CC BY", 5: "CC BY-SA", 9: "CC0", 10: "Public domain"}
def get(url, t=60):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=t).read()
def search(q):
    s = get("https://www.flickr.com/search/?" + urllib.parse.urlencode({"text": q, "license": "4,5,9,10"})).decode("utf8", "ignore")
    dec = json.JSONDecoder(); out = []
    for m in re.finditer(r'\{"_flickrModelRegistry":"photo-lite-models"', s):
        try: o, _ = dec.raw_decode(s, m.start())
        except Exception: continue
        out.append(o)
    return out
jobs = json.loads(sys.argv[1]); N = int(sys.argv[2]) if len(sys.argv) > 2 else 18
for d, qs in jobs.items():
    out = WK + d; os.makedirs(out, exist_ok=True)
    cf = out + "/credits.json"; cr = json.load(open(cf)) if os.path.exists(cf) else {}
    seen = {v.get("pid") for v in cr.values()}; k = len(cr)
    for q in qs:
        try: res = search(q)
        except Exception as e: print("ERR", q, e, flush=True); continue
        for o in res:
            if k >= N: break
            if o.get("license") not in LIC: continue
            sz = o["sizes"]["data"]; best = None
            for key in ["k", "h", "l", "c", "b"]:
                if key in sz and (sz[key]["data"]["width"] >= 1000 or sz[key]["data"]["height"] >= 1000):
                    best = sz[key]["data"]; break
            if not best: continue
            url = "https:" + best["url"].replace("\\/", "/")
            pid = url.split("/")[-1].split("_")[0]
            if pid in seen: continue
            seen.add(pid)
            try:
                data = get(url); name = f"f{k:02d}.jpg"; open(f"{out}/{name}", "wb").write(data)
                cr[name] = {"artist": o.get("realname") or o.get("username") or "Unknown", "license": LIC[o["license"]], "src": "Flickr",
                            "url": f"https://www.flickr.com/photos/{o.get('ownerNsid')}/{pid}", "pid": pid, "title": o.get("title", "")[:80]}
                json.dump(cr, open(cf, "w"), indent=1); k += 1
            except Exception as e: print("ERR dl", url, e, flush=True)
        time.sleep(2)
    print("DONE", d, k, flush=True)
