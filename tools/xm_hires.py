"""Replace small Met/Cleveland review copies with full-resolution downloads (<=1600px). usage: xm_hires.py stagedir n [n ...]"""
import sys, io, json, requests, concurrent.futures as cf
from PIL import Image
Image.MAX_IMAGE_PIXELS=200_000_000
D=sys.argv[1]; I=json.load(open(D+"/index.json")); S=requests.Session(); S.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
def up(n):
    c=I[n]
    if c["src"]=="met": u=c["img"].replace("/web-large/","/original/")
    elif c["src"]=="cma": u=c["img"].replace("_web.jpg","_print.jpg")
    else: return
    try:
        r=S.get(u,timeout=120); r.raise_for_status(); im=Image.open(io.BytesIO(r.content)).convert("RGB")
    except Exception as e: print("keep small",n,str(e)[:60]); return
    if max(im.size)<=max(c["orig_width"],c["orig_height"]): return
    c["orig_width"],c["orig_height"]=im.size; c["img"]=u; im.thumbnail((1600,1600)); im.save(f"{D}/{int(n):03d}.jpg",quality=85)
with cf.ThreadPoolExecutor(3) as ex: list(ex.map(up,sys.argv[2:]))
json.dump(I,open(D+"/index.json","w"),indent=1)
import collections
print(collections.Counter("big" if max(I[n]["orig_width"],I[n]["orig_height"])>=1200 else "small" for n in sys.argv[2:]))
