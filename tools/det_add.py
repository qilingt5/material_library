"""Add the reviewed detective images to assets/detective/. usage: det_add.py [stagedir]    (stagedir may hold copies named <stage>.jpg; anything missing is fetched from the image address)
tools/det_picks.json holds what was checked by eye and the museum's own record: only public-domain and CC0 files. Safe to run again: files already in the manifest are skipped."""
import json, sys, os, re, io, hashlib, requests
from PIL import Image
Image.MAX_IMAGE_PIXELS=None; T=os.path.dirname(os.path.abspath(__file__)); A=os.path.dirname(T)+"/assets"; D=sys.argv[1] if len(sys.argv)>1 else ""
UNIT={"npg":"National Portrait Gallery","chndm":"Cooper Hewitt, Smithsonian Design Museum","nmaahc":"National Museum of African American History and Culture","npm":"National Postal Museum","nmah":"National Museum of American History","saam":"Smithsonian American Art Museum"}
LIC={"CC0 1.0":"https://creativecommons.org/publicdomain/zero/1.0/","Public domain":"https://creativecommons.org/publicdomain/mark/1.0/"}
slug=lambda s: re.sub(r"[^A-Za-z0-9]+","_",s).strip("_")[:60].strip("_"); have={json.loads(l)["file"] for l in open(A+"/manifest.jsonl",encoding="utf-8")}; n=0
def picture(c):
    p=f"{D}/{c['stage']}.jpg"
    if D and os.path.exists(p): return open(p,"rb").read()
    r=requests.get(c["image"],headers={"User-Agent":"material-library-image-research/1.0 (generic script)"},timeout=90); r.raise_for_status(); im=Image.open(io.BytesIO(r.content)).convert("RGB"); im.thumbnail((1600,1600),Image.LANCZOS); b=io.BytesIO(); im.save(b,"JPEG",quality=90); return b.getvalue()
with open(A+"/manifest.jsonl","a",encoding="utf-8") as M, open(A+"/annotations.jsonl","a",encoding="utf-8") as N:
    for c in json.load(open(T+"/det_picks.json",encoding="utf-8")):
        cat,form=c["cls"].split("/"); u=c["unit"]; rel=f"detective/{cat}/{'si_'+u if u in UNIT else u}_{slug(c['title'])}.jpg"
        if rel in have: continue
        have.add(rel); data=picture(c); os.makedirs(os.path.dirname(f"{A}/{rel}"),exist_ok=True); open(f"{A}/{rel}","wb").write(data); w,h=Image.open(io.BytesIO(data)).size; lic=c.get("license","CC0 1.0")
        M.write(json.dumps({"file":rel,"group":"detective","subject":cat,"title":c["title"],"source_page":c["source_page"],"source_file":c["image"],"license":lic,"license_url":LIC[lic],"author":c["maker"],"credit":c["credit"],"description":c["title"],
            "orig_width":c["ow"],"orig_height":c["oh"],"width":w,"height":h,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"category":c.get("collection") or "Smithsonian, "+UNIT[u],"source":c.get("source") or "Smithsonian Open Access","artist":c["maker"],"date_text":c["date"],"object_id":c["object_id"]},ensure_ascii=False)+"\n")
        N.write(json.dumps({"file":rel,"score":c["score"],"class":"detective/"+c["cls"],"subject":f"{c['title']}, {c['maker']}, {c['date']}"[:140],"features":c["features"],"tags":c["tags"]+["relevance:core"]},ensure_ascii=False)+"\n"); n+=1
print("added",n)
