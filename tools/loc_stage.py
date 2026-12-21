"""Select LoC candidates (title heuristics), download to staging, write meta.json (keyless tile.loc.gov). usage: loc_stage.py loc.json stage_dir"""
import json, sys, os, io, re, time, collections, requests
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
d=json.load(open(sys.argv[1])); st=sys.argv[2]; os.makedirs(st,exist_ok=True)
SKIP={"Euclid","Archimedes","Hypatia","Pythagoras","John Napier","Horace","Cicero","Virgil","Homer","Ovid","Confucius","Li Bai","Omar Khayyam","Thomas Hardy","Robert Boyle","William Harvey","Euripides","Percy Bysshe Shelley","John Keats","Jane Austen","Tycho Brahe","Johannes Kepler","Nicolaus Copernicus","Ptolemy (astronomer)","Handel","George Frideric Handel","Aristotle","Petrarch","William Wordsworth","Giovanni Boccaccio"}
NOISE=re.compile(r"house|avenue|school|church|designer|harum|illinois|ohio|park|cottage|homestead|panel|strickler|mutter|garden|grounds|statue|monument|sculpture|stamp|trademark|theatrical production|mechanism|apparatus|diagram|illustration|microscope|calculating|safety lamp|ship|boarding|gun|siegfried|home of|bridge|compound|woodcut|title page|chorus|federal|wpa|trojan|playshop|look - job|\bfather\b|\bmother\b|caruso|bust portrait, matu",re.I)
CAP={"Marie Curie":4,"Friedrich Schiller":3,"Oscar Wilde":3,"Ludwig van Beethoven":5,"Giacomo Puccini":3,"Richard Wagner":3,"Igor Stravinsky":3}
sel=[]; cnt=collections.Counter()
for p,v in d.items():
    if p in SKIP: continue
    seen=set()
    for x in v:
        if NOISE.search(x["title"]): continue
        key=(x["title"],x["date"])
        if key in seen: continue
        seen.add(key)
        if cnt[p]>=CAP.get(p,3): break
        cnt[p]+=1; sel.append(x)
print("selected",len(sel),dict(cnt))
def fetch(ir):
    i,x=ir; pth=f"{st}/{i:03d}.jpg"
    if os.path.exists(pth): return (i,x)
    S=requests.Session(); S.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
    for k in range(3):
        try:
            r=S.get(x["image"],timeout=(10,40))
            im=Image.open(io.BytesIO(r.content)).convert("RGB"); im.save(pth,quality=90); return (i,x)
        except Exception: time.sleep(2*(k+1))
    print("fail",i,x["title"][:40],flush=True); return None
with ThreadPoolExecutor(4) as ex: res=[r for r in ex.map(fetch,list(enumerate(sel))) if r]
meta=[{"idx":i,"unit":"LOC","person":x["person"],"title":x["title"],"date":[x["date"]],"type":[x["medium"]],"artist":[x["contributors"]],"url":x["url"],"media":x["image"],"id":x["id"],"credit":["Library of Congress Prints and Photographs Division"],"medium":[x["medium"]]} for i,x in res]
json.dump(meta,open(st+"/meta.json","w")); print("staged",len(meta))
