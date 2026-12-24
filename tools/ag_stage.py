"""Download review copies of the candidates. usage: ag_stage.py stagedir api.json si.jsonl [si.jsonl ...]"""
import sys, json, io, re, random, requests, concurrent.futures as cf
from PIL import Image
D=sys.argv[1]; C=[x for x in json.load(open(sys.argv[2])) if x["src"]!="loc" or not re.search(r"dome|class",x["title"],re.I)]
si={}
for p in sys.argv[3:]:
    for l in open(p):
        r=json.loads(l); si[r["id"]]=r
geo=[r for r in si.values() if "geometry" in r["topic"]]; random.seed(3); random.shuffle(geo); seen=set(); pick=[]
for r in geo:  # spread across makers and shapes
    key=re.sub(r"[^a-z]","",r["title"].lower().split(",",1)[-1])[:14]
    if key in seen: continue
    seen.add(key); pick.append(r)
    if len(pick)>=80: break
for r in pick+[r for r in si.values() if "ai" in r["topic"] and "punch" not in r["title"].lower()]:
    C.append(dict(topic="geometry" if r in pick else "ai",src="si",id=r["id"],title=r["title"],page=r["url"],
        img=r["media"]+("&" if "?" in r["media"] else "?")+"max=1400",date=(r["date"] or [""])[0],artist=(r["names"] or [""])[0],kind=(r["type"] or [""])[0]))
# LoC: keep a spread, not whole photo series
cnt={}; keep=[]
for x in C:
    if x["src"]=="loc":
        k=re.sub(r"[^a-z]","",x["title"].lower())[:22]; cnt[k]=cnt.get(k,0)+1
        if cnt[k]>2: continue
    keep.append(x)
C=keep; S=requests.Session(); S.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
def dl(n):
    try:
        r=S.get(C[n]["img"],timeout=60); r.raise_for_status(); im=Image.open(io.BytesIO(r.content)).convert("RGB")
    except Exception: return None
    C[n]["orig_width"],C[n]["orig_height"]=im.size
    im.thumbnail((1400,1400)); im.save(f"{D}/{n:03d}.jpg",quality=85); return n
with cf.ThreadPoolExecutor(4) as ex: ok=[n for n in ex.map(dl,range(len(C))) if n is not None]
json.dump({str(n):C[n] for n in ok},open(D+"/index.json","w"),indent=1)
print("staged",len(ok),"of",len(C))
