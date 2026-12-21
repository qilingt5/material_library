"""Download curated Met CC0 portraits of named people into assets/people/<field>/<person_slug>/ and append manifest records.
usage: people_download.py cache.jsonl picks.json"""
import json, os, re, sys, hashlib, io
import met
from PIL import Image
import people_registry as R
ROOT="/home/user/material_library/assets"; MANI=ROOT+"/manifest.jsonl"
cache={}
for l in open(sys.argv[1]): r=json.loads(l); cache[r["objectID"]]=r
picks=json.load(open(sys.argv[2]))
done={json.loads(l).get("object_id") for l in open(MANI)} if os.path.exists(MANI) else set()
def slug(t): return re.sub(r"[^a-z0-9]+","_",t.lower()).strip("_")[:50] or "x"
n=0
for it in picks:
    person=it["person"]; field,years,y,role=R.P[person]
    o=cache.get(it["id"]) or met.obj(it["id"])
    if not o or o["objectID"] in done: continue
    if not o.get("isPublicDomain"): print("not PD",o["objectID"]); continue
    r=met.get(o["primaryImage"] or o["primaryImageSmall"],stream=True,gap=0.3)
    if not r: print("skip",o["objectID"]); continue
    try:
        im=Image.open(io.BytesIO(r.content)).convert("RGB"); ow,oh=im.size
    except Exception: print("bad",o["objectID"]); continue
    if max(ow,oh)<700: print("small",o["objectID"],ow,oh); continue
    im.thumbnail((1600,1600)); w,h=im.size
    buf=io.BytesIO(); im.save(buf,"JPEG",quality=88,optimize=True); data=buf.getvalue()
    d=f"{ROOT}/people/{field}/{slug(person)}"; os.makedirs(d,exist_ok=True)
    path=f"{d}/met_{o['objectID']}_{slug(o['title'])}.jpg"
    open(path,"wb").write(data)
    who=o.get("artistDisplayName") or (o.get("culture") or "Unknown maker")+" (maker unknown)"
    rec={"file":os.path.relpath(path,ROOT),"group":"people","subject":person,"title":o["title"],
         "source_page":o["objectURL"],"source_file":o["primaryImage"],"license":"CC0 1.0",
         "license_url":"https://creativecommons.org/publicdomain/zero/1.0/","author":who,
         "credit":o.get("creditLine",""),"description":", ".join(x for x in [o["title"],o.get("objectDate"),o.get("medium")] if x)[:300],
         "orig_width":ow,"orig_height":oh,"width":w,"height":h,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),
         "category":"The Met, "+o.get("department",""),"source":"The Metropolitan Museum of Art Open Access",
         "object_id":o["objectID"],"person":person,"person_field":field,"person_years":years,"person_role":role,"era":R.era(y),
         "object_type":o.get("classification",""),"date_text":o.get("objectDate",""),"classification":o.get("classification",""),"medium":o.get("medium","")}
    with open(MANI,"a") as f: f.write(json.dumps(rec,ensure_ascii=False)+"\n")
    n+=1
    if n%20==0: print("downloaded",n,flush=True)
print("done",n)
