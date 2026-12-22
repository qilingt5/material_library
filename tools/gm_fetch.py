"""Gather public-domain / CC0 source images for the modern Greek series (keyless).
usage: gm_fetch.py stagedir  -> stagedir/NNN.jpg + index.json  (skips items already in the manifest)"""
import requests, json, time, io, sys, re, os
from PIL import Image
D=sys.argv[1]; os.makedirs(D,exist_ok=True)
S=requests.Session(); S.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
M=[json.loads(l) for l in open("/home/user/material_library/assets/manifest.jsonl")]
have={m.get("source_page","") for m in M}|{m.get("source_file","") for m in M}
def j(u,p=None):
    for k in range(3):
        try:
            r=S.get(u,params=p,timeout=40)
            if r.status_code==200: return r.json()
        except Exception: pass
        time.sleep(3)
    return {}
C=[]; seen=set()
def add(**c):
    if c["page"] in have or c["img"] in have or c["page"] in seen: return
    seen.add(c["page"]); C.append(c)
for q,n in (("Greek marble head",30),("Athena",14),("Parthenon",8),("Acropolis",8),("Socrates",6),("Plato",6),("Aristotle",6),("Greek marble statue",16),("caryatid",6)):
    for x in j("https://openaccess-api.clevelandart.org/api/artworks/",{"q":q,"cc0":1,"has_image":1,"limit":n}).get("data",[]):
        im=x.get("images") or {}; u=(im.get("print") or im.get("web") or {}).get("url")
        if u and x.get("share_license_status")=="CC0":
            add(src="cma",id=str(x["id"]),title=x.get("title",""),page=x.get("url",""),img=u,date=x.get("creation_date") or "",begin=x.get("creation_date_earliest"),
                artist=(x.get("creators") or [{}])[0].get("description","") if x.get("creators") else "",culture="; ".join(x.get("culture") or []),kind=x.get("type",""),q=q)
for q in ("Socrates","Plato philosopher","Aristotle","School of Athens","Diogenes","Pythagoras"):
    for x in j("https://api.wellcomecollection.org/catalogue/v2/images",{"query":q,"locations.license":"pdm,cc-0","pageSize":14}).get("results",[]):
        lic=x["locations"][0]["license"]["id"]; so=x.get("source") or {}
        add(src="wc",id=x["id"],title=so.get("title",""),page="https://wellcomecollection.org/works/"+so.get("id",""),
            img=x["locations"][0]["url"].replace("/info.json","/full/!1600,1600/0/default.jpg"),date="",begin=None,artist="",culture="",kind="print",q=q,lic=lic)
for q in ("Socrates","Plato","Aristotle","Diogenes"):
    for i in (j("https://collectionapi.metmuseum.org/public/collection/v1.1/search",{"q":q,"hasImages":"true","isPublicDomain":"true","limit":30}).get("objectIDs") or []):
        o=j(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{i}")
        time.sleep(0.2)
        t=o.get("title","")
        if o.get("isPublicDomain") and o.get("primaryImage") and re.search(q,t,re.I):
            add(src="met",id=str(i),title=t,page=o["objectURL"],img=o["primaryImage"],date=o.get("objectDate",""),begin=o.get("objectBeginDate"),
                artist=o.get("artistDisplayName",""),culture=o.get("culture",""),kind=o.get("classification",""),q=q)
idx={}; n=0
for c in C:
    try:
        r=S.get(c["img"],timeout=90); im=Image.open(io.BytesIO(r.content)).convert("RGB")
    except Exception: continue
    if max(im.size)<700: continue
    c["orig_width"],c["orig_height"]=im.size; im.thumbnail((1600,1600)); im.save(f"{D}/{n:03d}.jpg",quality=87,optimize=True); idx[str(n)]=c; n+=1
    if n%20==0: print(n,flush=True)
    json.dump(idx,open(D+"/index.json","w"))
print("done",n,"of",len(C))
