"""Download portrait_scan candidates to a staging folder and make numbered contact sheets for review.
usage: portrait_stage.py portraits.jsonl stage_dir"""
import json, sys, io, os, requests
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
src, D = sys.argv[1], sys.argv[2]; os.makedirs(D, exist_ok=True)
S=requests.Session(); S.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
C=[json.loads(l) for l in open(src)]
def fetch(i):
    for k in range(3):
        try:
            r=S.get(C[i]["img"],timeout=60)
            if r.status_code!=200: return None
            im=Image.open(io.BytesIO(r.content)).convert("RGB"); break
        except Exception: pass
    else: return None
    C[i]["orig_width"],C[i]["orig_height"]=im.size
    im.thumbnail((1600,1600)); im.save(f"{D}/{i:03d}.jpg",quality=88); return i
with ThreadPoolExecutor(3) as ex: ok=[i for i in ex.map(fetch,range(len(C))) if i is not None]
ok=[i for i in ok if max(C[i]["orig_width"],C[i]["orig_height"])>=600]
json.dump({str(i):C[i] for i in ok},open(D+"/index.json","w"),ensure_ascii=False)
font=ImageFont.load_default(size=24); cols,rows,cw,ch=6,4,270,270
for s in range(0,len(ok),cols*rows):
    batch=ok[s:s+cols*rows]; sheet=Image.new("RGB",(cols*cw,rows*ch),(30,30,30)); dr=ImageDraw.Draw(sheet)
    for k,i in enumerate(batch):
        x,y=(k%cols)*cw,(k//cols)*ch
        im=Image.open(f"{D}/{i:03d}.jpg"); im.thumbnail((cw-6,ch-30)); sheet.paste(im,(x+3+(cw-6-im.width)//2,y+27))
        dr.text((x+4,y+1),f"{i} {C[i].get('person',C[i].get('world',''))[:17]}",fill=(255,255,0),font=font)
    sheet.save(f"{D}/sheet{s//(cols*rows)}.jpg",quality=85)
print("downloaded",len(ok),"of",len(C))
