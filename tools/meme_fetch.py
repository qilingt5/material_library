"""Keyless sources for the reaction pack. usage: meme_fetch.py workdir emoji.json
- Noto animated emoji (CC BY 4.0) from fonts.gstatic.com
- CC0 cat / dog / gull / raccoon / goat / frog photos from iNaturalist through GBIF"""
import sys, os, json, time, io, requests
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
W=sys.argv[1]; E=json.load(open(sys.argv[2])); os.makedirs(W+"/noto",exist_ok=True); os.makedirs(W+"/photo",exist_ok=True)
S=requests.Session(); S.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
BLOCK={"1f595","1f52b","1f52a","1f5e1","1f4a3","1f6ac","26b0","26b1","1fa78"}
EXTRA={"1f525","1f4af","2728","1f389","1f38a","1f3c6","1f680","1f4a1","1f4aa","1f440","1f4a5","1f4a6","1f4a8","1f4ab","1f4ac","1f4a4","2615","1f37f","1f355","1f370","1f382","1f973","1f4c8","1f4c9","1f4b8","1f48e","1f451","1f6a8","23f0","231b","1f3b5","1f3b6","1f3a7","1f3a4","1f381","1f388","2764_fe0f","1f514","1f4e3","2705","274c","2753","2757","1f4bb","1f4f1","1f3af","1f9e0","1fae1","1f9ca","1f344","1f308","26a1","2b50","1f31f","1f31a","1f31d"}
def cp(u): return u.lower().replace("-","_")
want={cp(e["unified"]):e for e in E if e["unified"].split("-")[0].lower() not in BLOCK and
      (e["category"] in("Smileys & Emotion","People & Body","Animals & Nature","Activities") or cp(e["unified"]) in EXTRA)}
def noto(item):
    k,e=item; p=f"{W}/noto/{k}.webp"
    if os.path.exists(p): return 1
    for t in range(3):
        try:
            r=S.get(f"https://fonts.gstatic.com/s/e/notoemoji/latest/{k}/512.webp",timeout=60)
        except requests.RequestException: time.sleep(2); continue
        if r.status_code==200: open(p,"wb").write(r.content); return 1
        return 0
    return 0
with ThreadPoolExecutor(8) as x: print("noto",sum(x.map(noto,want.items())),"of",len(want),flush=True)
INAT="50c9509d-22c7-4a22-a47d-8c48425ef4a7"
def api(url,p):
    for t in range(5):
        try: r=S.get(url,params=p,timeout=60)
        except requests.RequestException: time.sleep(2**t); continue
        if r.status_code==200: return r.json()
        time.sleep(2**t*2)
cand=[]
for label,name,n in (("cat","Felis catus",110),("dog","Canis lupus familiaris",90),("gull","Larus",40),("raccoon","Procyon lotor",30),("goat","Capra hircus",30),("frog","Litoria caerulea",20),("duck","Anas platyrhynchos domesticus",20),("alpaca","Vicugna pacos",15)):
    key=api("https://api.gbif.org/v1/species/match",{"name":name}).get("usageKey"); got=0; off=0; seen=set()
    while got<n and off<900:
        d=api("https://api.gbif.org/v1/occurrence/search",dict(mediaType="StillImage",license="CC0_1_0",datasetKey=INAT,taxonKey=key,limit=100,offset=off)); off+=100
        if not d or not d["results"]: break
        for o in d["results"]:
            if got>=n: break
            ms=[m for m in o.get("media",[]) if ("publicdomain/zero" in (m.get("license") or "") or "cc0" in (m.get("license") or "").lower()) and "inaturalist-open-data" in m.get("identifier","")]
            who=ms and (ms[0].get("creator") or ms[0].get("rightsHolder"))
            if not ms or (label,who,o.get("eventDate","")[:10]) in seen: continue
            seen.add((label,who,o.get("eventDate","")[:10]))
            cand.append(dict(id=f"{label}_{o['key']}",animal=label,image=ms[0]["identifier"],author=who or "unknown (iNaturalist observer)",page=ms[0].get("references") or f"https://www.gbif.org/occurrence/{o['key']}")); got+=1
    print(label,got,flush=True)
json.dump(cand,open(W+"/cand.json","w"))
def photo(c):
    p=f"{W}/photo/{c['id']}.jpg"
    if os.path.exists(p): return 1
    try:
        r=S.get(c["image"].replace("original","large"),timeout=60)
        im=Image.open(io.BytesIO(r.content)).convert("RGB")
        if max(im.size)<900: return 0
        im.save(p,quality=92); return 1
    except Exception: return 0
with ThreadPoolExecutor(4) as x: print("photos",sum(x.map(photo,cand)),"of",len(cand))
