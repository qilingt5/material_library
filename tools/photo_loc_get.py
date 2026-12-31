"""Fetch photographs of the Carol M. Highsmith Archive from the Library of Congress image service (IIIF), one at a time.
usage: photo_loc_get.py NUMBERS.txt LOC.json OUTDIR SIDE [gap seconds]      SIDE = longest side in px. Writes NUMBER.jpg and NUMBER.json (size of the original scan).
Waits a minute when the server is overloaded (503 or no answer), gives up after 40 such waits in a row, and stops at once on 429 or 403. Safe to run again: it only fetches what is missing."""
import json, os, sys, time, requests
S=requests.Session(); S.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-license asset collection; polite sequential client)"
def base(no): return f"https://tile.loc.gov/image-services/iiif/service:pnp:highsm:{int(no)//100*100:05d}:{no}"
def get(u):
    for k in range(40):
        try: r=S.get(u,timeout=60)
        except requests.RequestException: r=None
        if r is not None and r.status_code in(429,403): print("asked to stop",r.status_code,r.headers.get("retry-after"),flush=True); sys.exit(2)
        if r is not None and r.status_code<500: return r
        print("busy",time.strftime("%T"),r.status_code if r is not None else "no answer",flush=True); time.sleep(60)
    sys.exit("the server stayed overloaded")
if __name__=="__main__":
    src,meta,D,side=sys.argv[1:5]; M=json.load(open(meta))["files"]; gap=float(sys.argv[5]) if len(sys.argv)>5 else 1.5; os.makedirs(D,exist_ok=True); n=bad=0; todo=[x for x in open(src).read().split() if any("iiif/service" in u for u in M[x]["images"])]
    for no in todo:
        f=f"{D}/{no}.jpg"
        if os.path.exists(f): continue
        r=get(f"{base(no)}/full/!{side},{side}/0/default.jpg")
        if r.status_code==200 and r.content[:3]==b"\xff\xd8\xff": open(f,"wb").write(r.content); n+=1
        else: bad+=1; print("no picture",no,r.status_code,flush=True)
        time.sleep(gap)
    if int(side)>1000:
        for no in todo:
            f=f"{D}/{no}.json"
            if os.path.exists(f) or not os.path.exists(f[:-5]+".jpg"): continue
            r=get(base(no)+"/info.json")
            if r.status_code==200: i=r.json(); json.dump([i["width"],i["height"]],open(f,"w"))
            else: bad+=1; print("no size",no,r.status_code,flush=True)
            time.sleep(gap)
    print("done",n,"failed",bad,flush=True)
