"""Download selected Met CC0 images (web-large) into assets/greek/<period>/<bucket>/ and append manifest records.
usage: met_download.py cache.jsonl selection.json"""
import json, os, re, sys, hashlib
import met
from PIL import Image
import io
ROOT="/home/user/material_library/assets"; MANI=ROOT+"/manifest.jsonl"
cache={}
for l in open(sys.argv[1]): r=json.loads(l); cache[r["objectID"]]=r
sel=json.load(open(sys.argv[2]))
done={json.loads(l).get("object_id") for l in open(MANI)} if os.path.exists(MANI) else set()
def slug(t): return re.sub(r"[^A-Za-z0-9]+","_",t).strip("_")[:70] or "object"
n=0
for period,items in sel.items():
    for it in items:
        o=cache[it["id"]]
        if o["objectID"] in done: continue
        r=met.get(o["primaryImage"] or o["primaryImageSmall"],stream=True,gap=0.3)
        if not r: print("skip",o["objectID"]); continue
        try:
            im=Image.open(io.BytesIO(r.content)); im=im.convert("RGB"); ow,oh=im.size
        except Exception: print("bad",o["objectID"]); continue
        if max(ow,oh)<900: print("small",o["objectID"],ow,oh); continue
        im.thumbnail((1600,1600)); w,h=im.size
        buf=io.BytesIO(); im.save(buf,"JPEG",quality=88,optimize=True); data=buf.getvalue()
        d=f"{ROOT}/greek/{period}/{it['bucket']}"; os.makedirs(d,exist_ok=True)
        path=f"{d}/met_{o['objectID']}_{slug(o['title'])}.jpg"
        open(path,"wb").write(data)
        who=o.get("artistDisplayName") or (o.get("culture") or "Unknown maker")+" (maker unknown)"
        rec={"file":os.path.relpath(path,ROOT),"group":"greek","subject":period,"title":o["title"],
             "source_page":o["objectURL"],"source_file":o["primaryImage"],"license":"CC0 1.0",
             "license_url":"https://creativecommons.org/publicdomain/zero/1.0/","author":who,
             "credit":o.get("creditLine",""),"description":", ".join(x for x in [o["title"],o.get("objectDate"),o.get("medium")] if x)[:300],
             "orig_width":ow,"orig_height":oh,"width":w,"height":h,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),
             "category":"The Met, "+o.get("department",""),"source":"The Metropolitan Museum of Art Open Access",
             "object_id":o["objectID"],"period":period,"object_type":it["bucket"],"met_period":o.get("period",""),
             "culture":o.get("culture",""),"date_text":o.get("objectDate",""),"begin_year":o.get("objectBeginDate"),
             "end_year":o.get("objectEndDate"),"classification":o.get("classification",""),"medium":o.get("medium","")}
        with open(MANI,"a") as f: f.write(json.dumps(rec,ensure_ascii=False)+"\n")
        n+=1
        if n%25==0: print("downloaded",n,flush=True)
print("done",n)
