"""Add the reviewed Sisyphus artworks to assets/sisyphus/. usage: sis_add.py stagedir    (stagedir: index.json from a Wikimedia Commons search plus NNN.jpg copies, longest side 1600 px)
Only public-domain and CC0 files are taken. PICKS holds what was checked by eye and the facts for each work; Commons fields are too uneven to use as they are."""
import json, sys, os, re, hashlib, shutil
from PIL import Image
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/assets"; D=sys.argv[1]; I=json.load(open(D+"/index.json"))
# stage number | score | category/form | title | maker | date | holder | features | tags
PICKS=[l.split("|") for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"sis_picks.txt"),encoding="utf-8").read().splitlines() if l.strip() and not l.startswith("#")]
LIC={"Public domain":("Public domain","https://creativecommons.org/publicdomain/mark/1.0/"),"CC0":("CC0 1.0","https://creativecommons.org/publicdomain/zero/1.0/")}
slug=lambda s: re.sub(r"[^A-Za-z0-9]+","_",s).strip("_")[:60].strip("_")
have={json.loads(l)["file"] for l in open(A+"/manifest.jsonl",encoding="utf-8")}; n=0
with open(A+"/manifest.jsonl","a",encoding="utf-8") as M, open(A+"/annotations.jsonl","a",encoding="utf-8") as N:
    for k,score,cls,title,maker,date,holder,feat,tags in PICKS:
        c=I[int(k)]; lic,lurl=LIC[c["lic"]]; cat,form=cls.split("/"); rel=f"sisyphus/{cat}/commons_{slug(maker.split(',')[0]+' '+title)}.jpg"
        if rel in have: continue
        os.makedirs(os.path.dirname(f"{A}/{rel}"),exist_ok=True); shutil.copyfile(f"{D}/{int(k):03d}.jpg",f"{A}/{rel}"); data=open(f"{A}/{rel}","rb").read(); w,h=Image.open(f"{A}/{rel}").size
        M.write(json.dumps({"file":rel,"group":"sisyphus","subject":cat,"title":title,"source_page":c["page"].split("?")[0],"source_file":c["url"].split("?")[0],"license":lic,"license_url":lurl,"author":maker,"credit":f"{holder}, via Wikimedia Commons","description":feat,
            "orig_width":c["w"],"orig_height":c["h"],"width":w,"height":h,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"category":"Wikimedia Commons","source":"Wikimedia Commons","artist":maker,"date_text":date},ensure_ascii=False)+"\n")
        N.write(json.dumps({"file":rel,"score":float(score),"class":"sisyphus/"+cls,"subject":f"{title}, {maker}, {date}"[:140],"features":feat,"tags":tags.split(",")+["relevance:core"]},ensure_ascii=False)+"\n"); n+=1
print("added",n)
