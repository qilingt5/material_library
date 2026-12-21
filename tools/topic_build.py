"""Download reviewed topic picks (Met / Smithsonian / Library of Congress, all keyless) into assets/<group>/<bucket>/
and append manifest records.   usage: topic_build.py picks.json
pick fields: src(met|si|loc), id, group, bucket, title, artist, date, medium, credit, page, img, unit(optional)"""
import json, os, re, sys, hashlib, io, time, requests
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
import met
ROOT="/home/user/material_library/assets"; MANI=ROOT+"/manifest.jsonl"
picks=json.load(open(sys.argv[1]))
done={json.loads(l).get("pick_id") for l in open(MANI)}
def slug(t): return re.sub(r"[^A-Za-z0-9]+","_",t).strip("_")[:60] or "x"
S=requests.Session(); S.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
def fetch(p):
    url=p["img"]
    for k in range(4):
        try:
            if p["src"]=="met": r=met.get(url,stream=True,gap=0.3)
            else:
                r=S.get(url+("&max=1800" if p["src"]=="si" else ""),timeout=(10,60))
                if r.status_code!=200: r=None
            if r is not None: return r.content
        except Exception: pass
        time.sleep(3*(k+1))
    return None
LIC={"met":("CC0 1.0","https://creativecommons.org/publicdomain/zero/1.0/","The Metropolitan Museum of Art Open Access"),
     "si":("CC0 1.0","https://creativecommons.org/publicdomain/zero/1.0/","Smithsonian Open Access"),
     "loc":("No known restrictions (Library of Congress)","https://www.loc.gov/rr/print/res/rights.html","Library of Congress Prints & Photographs")}
todo=[p for p in picks if f"{p['src']}:{p['id']}" not in done]
print("to fetch",len(todo),flush=True)
with ThreadPoolExecutor(4 if todo and todo[0]["src"]!="met" else 1) as ex: blobs=list(ex.map(fetch,todo))
n=0
for p,blob in zip(todo,blobs):
    if not blob: print("skip",p["id"],p["title"][:40]); continue
    try: im=Image.open(io.BytesIO(blob)).convert("RGB")
    except Exception: print("bad",p["id"]); continue
    ow,oh=im.size
    if max(ow,oh)<700: print("small",p["id"],ow,oh); continue
    im.thumbnail((1800,1800)); w,h=im.size
    buf=io.BytesIO(); im.save(buf,"JPEG",quality=88,optimize=True); data=buf.getvalue()
    lic,lurl,srcname=LIC[p["src"]]
    pre={"met":"met","si":"si_"+(p.get("unit") or "x").lower(),"loc":"loc"}[p["src"]]
    d=f"{ROOT}/{p['group']}/{p['bucket']}"; os.makedirs(d,exist_ok=True)
    path=f"{d}/{pre}_{slug(str(p['id']).split(':')[-1])}_{slug(p['title'])[:40]}.jpg"
    open(path,"wb").write(data)
    rec={"file":os.path.relpath(path,ROOT),"group":p["group"],"subject":p["bucket"],"title":p["title"],"source_page":p["page"],"source_file":p["img"],
      "license":lic,"license_url":lurl,"author":p.get("artist") or "Unidentified maker","credit":p.get("credit") or srcname,
      "description":", ".join(x for x in [p["title"],p.get("date"),p.get("medium")] if x)[:300],
      "orig_width":ow,"orig_height":oh,"width":w,"height":h,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),
      "category":srcname,"source":srcname,"pick_id":f"{p['src']}:{p['id']}","object_type":p.get("type",""),"date_text":p.get("date",""),
      "artist":p.get("artist",""),"artist_years":p.get("artist_years","")}
    with open(MANI,"a") as f: f.write(json.dumps(rec,ensure_ascii=False)+"\n")
    n+=1
    if n%25==0: print("saved",n,flush=True)
print("done",n)
