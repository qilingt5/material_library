"""Download review copies of a capped, spread-out Christmas shortlist. usage: xm_stage.py stagedir api.json si.jsonl"""
import sys, json, io, re, random, collections, requests, concurrent.futures as cf
from PIL import Image
D=sys.argv[1]; api=json.load(open(sys.argv[2])); random.seed(12)
BAD=re.compile(r"grinch|rudolph|hummel|snoopy|peanuts|disney|mickey",re.I)
for r in (json.loads(l) for l in open(sys.argv[3])):
    kind=(r["type"] or [""])[0]
    api.append(dict(topic="xmas",src="si",id=r["id"],title=r["title"],page=r["url"],img=r["media"]+("&" if "?" in r["media"] else "?")+"max=1400",
        date=(r["date"] or [""])[0],artist=(r["names"] or [""])[0],kind=kind,unit=r["unit"]))
random.shuffle(api); seen=collections.Counter(); per=collections.Counter(); C=[]; CAP={"met":90,"cma":60,"loc":80,"si":80,"wc":37}
for x in api:
    if BAD.search(x["title"]+" "+x.get("artist","")): continue
    k=(x["src"],re.sub(r"[^a-z]","",x["title"].lower())[:20])
    if seen[k]>=2 or per[x["src"]]>=CAP[x["src"]]: continue
    seen[k]+=1; per[x["src"]]+=1; C.append(x)
C.sort(key=lambda x:(x["src"],x["title"]))
S=requests.Session(); S.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
def dl(n):
    try:
        r=S.get(C[n]["img"],timeout=60); r.raise_for_status(); im=Image.open(io.BytesIO(r.content)).convert("RGB")
    except Exception: return None
    C[n]["orig_width"],C[n]["orig_height"]=im.size
    im.thumbnail((1400,1400)); im.save(f"{D}/{n:03d}.jpg",quality=85); return n
with cf.ThreadPoolExecutor(4) as ex: ok=[n for n in ex.map(dl,range(len(C))) if n is not None]
json.dump({str(n):C[n] for n in ok},open(D+"/index.json","w"),indent=1)
print("staged",len(ok),"of",len(C),dict(per))
