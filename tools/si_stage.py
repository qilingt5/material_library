"""Download a capped selection of Smithsonian candidates to a staging dir (keyless ids.si.edu) and make contact sheets.
usage: si_stage.py all.json stage_dir"""
import json, sys, os, io, re, collections, time, requests
from PIL import Image, ImageDraw, ImageFont
rs=json.load(open(sys.argv[1])); st=sys.argv[2]; os.makedirs(st,exist_ok=True)
CAP={"Benjamin Franklin":3,"Omar Khayyam":3,"Walt Whitman":6,"Mark Twain":6,"Leonardo da Vinci":4,"Thomas Edison":6,"John Milton":3,"Edgar Allan Poe":5,"Voltaire":4}
cnt=collections.Counter(); sel=[]
for r in rs:
    c=CAP.get(r["person"],6)
    if cnt[r["person"]]>=c: continue
    cnt[r["person"]]+=1; sel.append(r)
from concurrent.futures import ThreadPoolExecutor
def fetch(ir):
    i,r=ir; p=f"{st}/{i:03d}.jpg"
    if os.path.exists(p): return (i,r)
    S=requests.Session(); S.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
    for k in range(3):
        try:
            x=S.get(r["media"]+"&max=1600",timeout=(10,40))
            im=Image.open(io.BytesIO(x.content)).convert("RGB"); im.save(p,quality=90); return (i,r)
        except Exception as e: time.sleep(2*(k+1))
    print("fail",i,r["title"][:40],flush=True); return None
with ThreadPoolExecutor(8) as ex: res=[x for x in ex.map(fetch,list(enumerate(sel))) if x]
json.dump([dict(idx=i,**r) for i,r in res],open(st+"/meta.json","w"))
print("staged",len(res),"of",len(sel))
