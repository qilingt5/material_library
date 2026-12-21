"""Download GBIF/iNaturalist CC0 candidates -> assets/<animals|plants>/<group>/ + manifest records."""
import json, os, re, io, hashlib, time, requests
from PIL import Image
ROOT="/home/user/material_library/assets"; MANI=ROOT+"/manifest.jsonl"
CAND="/tmp/claude-0/s/924189800458/scratchpad/gbif_cand.jsonl"
S=requests.Session(); S.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
done={json.loads(l).get("gbif_key") for l in open(MANI)}
def slug(t): return re.sub(r"[^A-Za-z0-9]+","_",t or "").strip("_")[:60] or "x"
n=0; last=0
for l in open(CAND):
    c=json.loads(l)
    if c["gbif_key"] in done: continue
    g=c["group"].split("-")[0]; dom=c["class_hint"].split("/")[0]
    w=0.3-(time.time()-last)
    if w>0: time.sleep(w)
    last=time.time()
    data=None
    for u in (c["image"], c["image"].replace("original","large")):
        try:
            r=S.get(u,timeout=60)
        except requests.RequestException: continue
        if r.status_code==200: data=r.content; break
    if not data: print("skip",c["gbif_key"]); continue
    try:
        im=Image.open(io.BytesIO(data)).convert("RGB"); ow,oh=im.size
    except Exception: print("bad",c["gbif_key"]); continue
    if max(ow,oh)<800: print("small",c["gbif_key"],ow,oh); continue
    im.thumbnail((1600,1600)); w,h=im.size
    buf=io.BytesIO(); im.save(buf,"JPEG",quality=88,optimize=True); out=buf.getvalue()
    d=f"{ROOT}/{dom}/{g}"; os.makedirs(d,exist_ok=True)
    path=f"{d}/gbif_{c['gbif_key']}_{slug(c['species'] or c['scientific'])}.jpg"
    open(path,"wb").write(out)
    rec={"file":os.path.relpath(path,ROOT),"group":dom,"subject":g,"title":c["scientific"] or "",
         "source_page":c["source_page"],"source_file":c["image"],"license":"CC0 1.0",
         "license_url":"https://creativecommons.org/publicdomain/zero/1.0/","author":c["creator"] or "unknown (iNaturalist observer)",
         "credit":"iNaturalist observation via GBIF","description":f"{c['species'] or c['scientific']} ({c['family']}, {c['order']}), {c.get('country') or ''}",
         "orig_width":ow,"orig_height":oh,"width":w,"height":h,"bytes":len(out),"sha256":hashlib.sha256(out).hexdigest(),
         "category":"GBIF occurrence (iNaturalist research data)","source":"GBIF / iNaturalist (CC0)","gbif_key":c["gbif_key"],
         "scientific_name":c["scientific"],"family":c["family"],"order":c["order"],"country":c.get("country"),"observed":c.get("date")}
    open(MANI,"a").write(json.dumps(rec,ensure_ascii=False)+"\n"); n+=1
    if n%25==0: print("downloaded",n,flush=True)
print("done",n)
