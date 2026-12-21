"""Add reviewed portraits from the portrait_stage folder to assets/people, with manifest records and annotations.
usage: portrait_add.py stage_dir  < lines "stage_no|score|form|subject|features|tags" """
import json, sys, os, re, io, hashlib, shutil
from PIL import Image
import people_registry as R
A="/home/user/material_library/assets"; D=sys.argv[1]
IDX=json.load(open(D+"/index.json"))
def slug(s): return re.sub(r"[^a-z0-9]+","_",s.lower()).strip("_")[:50]
seen={json.loads(l).get("pick_id") for l in open(A+"/manifest.jsonl")}
n=0
with open(A+"/manifest.jsonl","a") as M, open(A+"/annotations.jsonl","a") as N:
    for line in sys.stdin:
        p=[x.strip() for x in line.split("|")]
        if len(p)!=6: continue
        c=IDX[p[0]]; pid=f"{c['src']}:{c['id']}"
        if pid in seen: continue
        person=c["person"]; field,years,y,role=R.P[person]
        d=f"{A}/people/{field}/{slug(person)}"; os.makedirs(d,exist_ok=True)
        pre={"wellcome":"wellcome","cma":"cma"}[c["src"]]
        path=f"{d}/{pre}_{re.sub(r'[^A-Za-z0-9]+','_',c['id'])}_{slug(person)}.jpg"
        src=f"{D}/{int(p[0]):03d}.jpg"; shutil.copyfile(src,path)
        data=open(path,"rb").read(); w,h=Image.open(path).size
        srcname={"wellcome":"Wellcome Collection","cma":"Cleveland Museum of Art Open Access"}[c["src"]]
        lic,lurl=("Public Domain Mark","https://creativecommons.org/share-your-work/public-domain/pdm/") if c["src"]=="wellcome" else ("CC0 1.0","https://creativecommons.org/publicdomain/zero/1.0/")
        rel=os.path.relpath(path,A)
        date=c.get("date") or (re.search(r"\b1[4-9]\d\d\b",c["title"]) or [""])[0]
        M.write(json.dumps({"file":rel,"group":"people","subject":person,"title":c["title"],"source_page":c["page"],"source_file":c["img"],
          "license":lic,"license_url":lurl,"author":c.get("artist") or "Unidentified maker","credit":c.get("credit") or srcname,"description":c["title"][:300],
          "orig_width":c["orig_width"],"orig_height":c["orig_height"],"width":w,"height":h,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),
          "category":srcname,"source":srcname,"pick_id":pid,"person":person,"person_field":field,"person_years":years,"person_role":role,"era":R.era(y),
          "object_type":p[2],"date_text":date,"artist":c.get("artist",""),"artist_years":""},ensure_ascii=False)+"\n")
        N.write(json.dumps({"file":rel,"score":float(p[1]),"class":f"people/{field}/{p[2]}","subject":p[3],"features":p[4],"tags":[t.strip() for t in p[5].split(",")]},ensure_ascii=False)+"\n")
        n+=1
print("added",n)
