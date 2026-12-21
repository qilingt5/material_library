"""Add reviewed scene backdrops to assets/scenes/<world>/, with manifest records and annotations.
usage: scene_add.py stage1 stage2  < lines "batch:no|world|score|form|subject|features|tags" """
import json, sys, os, re, hashlib, shutil
from PIL import Image
A="/home/user/material_library/assets"
ST={"1":sys.argv[1],"2":sys.argv[2]}
IDX={k:json.load(open(v+"/index.json")) for k,v in ST.items()}
def slug(s): return re.sub(r"[^a-z0-9]+","_",s.lower()).strip("_")[:45]
SRC={"loc":("Library of Congress Prints & Photographs","https://www.loc.gov/rr/print/res/rights.html"),
     "wellcome":("Wellcome Collection","https://creativecommons.org/share-your-work/public-domain/pdm/"),
     "cma":("Cleveland Museum of Art Open Access","https://creativecommons.org/publicdomain/zero/1.0/")}
seen={json.loads(l).get("pick_id") for l in open(A+"/manifest.jsonl")}
n=0
with open(A+"/manifest.jsonl","a") as M, open(A+"/annotations.jsonl","a") as N:
    for line in sys.stdin:
        p=[x.strip() for x in line.split("|")]
        if len(p)!=7: continue
        b,no=p[0].split(":"); c=IDX[b][no]; world=p[1]; pid=f"{c['src']}:{c['id']}"
        if pid in seen: continue
        seen.add(pid)
        d=f"{A}/scenes/{world}"; os.makedirs(d,exist_ok=True)
        path=f"{d}/{c['src']}_{re.sub(r'[^A-Za-z0-9]+','_',c['id'])}_{slug(p[4])}.jpg"
        shutil.copyfile(f"{ST[b]}/{int(no):03d}.jpg",path)
        data=open(path,"rb").read(); w,h=Image.open(path).size
        name,lurl=SRC[c["src"]]; rel=os.path.relpath(path,A)
        M.write(json.dumps({"file":rel,"group":"scenes","subject":world,"title":c["title"],"source_page":c["page"],"source_file":c["img"],
          "license":c["license"],"license_url":lurl,"author":c.get("artist") or "Unidentified maker","credit":name,"description":c["title"][:300],
          "orig_width":c["orig_width"],"orig_height":c["orig_height"],"width":w,"height":h,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),
          "category":name,"source":name,"pick_id":pid,"object_type":p[3],"date_text":c.get("date",""),"artist":c.get("artist",""),"artist_years":""},ensure_ascii=False)+"\n")
        N.write(json.dumps({"file":rel,"score":float(p[2]),"class":f"scenes/{world}/{p[3]}","subject":p[4],"features":p[5],"tags":[t.strip() for t in p[6].split(",")]},ensure_ascii=False)+"\n")
        n+=1
print("added",n)
