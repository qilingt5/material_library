"""Collect CC0 iNaturalist photos via GBIF occurrence API. usage: gbif_collect.py  -> scratchpad/gbif_cand.jsonl
Only keeps media whose OWN licence is CC0/public-domain (occurrence licence alone is not enough)."""
import requests, time, json, sys, collections
S=requests.Session(); S.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
API="https://api.gbif.org/v1/occurrence/search"; INAT="50c9509d-22c7-4a22-a47d-8c48425ef4a7"
OUT="/tmp/claude-0/s/924189800458/scratchpad/gbif_cand.jsonl"
GROUPS_ALL=[("mammals",359,60,"animals/mammals"),("birds",212,90,"animals/birds"),("reptiles",358,40,"animals/reptiles"),
        ("amphibians",131,30,"animals/amphibians"),("grasses",3073,60,"plants/grasses"),
        ("reptiles-squamata",11592253,25,"animals/reptiles"),("reptiles-turtles",11418114,10,"animals/reptiles"),("reptiles-crocodilians",11493978,5,"animals/reptiles")]
GROUPS=[g for g in GROUPS_ALL if (len(sys.argv)<2 or g[0] in sys.argv[1:])]
_l=[0.0]
def get(p):
    for t in range(6):
        w=0.35-(time.time()-_l[0])
        if w>0: time.sleep(w)
        _l[0]=time.time()
        try: r=S.get(API,params=p,timeout=60)
        except requests.RequestException: time.sleep(2**t); continue
        if r.status_code==200: return r.json()
        time.sleep(min(2**t*2,60))
    return None
def okmedia(m):
    l=(m.get("license") or "").lower()
    return ("publicdomain/zero" in l or "cc0" in l) and "inaturalist-open-data" in (m.get("identifier") or "") and m.get("type","StillImage")=="StillImage"
base=dict(mediaType="StillImage",license="CC0_1_0",datasetKey=INAT,basisOfRecord="HUMAN_OBSERVATION")
done=set()
try: done={json.loads(l)["species_key"] for l in open(OUT)}
except FileNotFoundError: pass
for name,tk,target,cls in GROUPS:
    f=get(dict(base,taxonKey=tk,limit=0,facet="speciesKey",facetLimit=1000))
    sp=[c["name"] for c in f["facets"][0]["counts"]]
    print(name,"species with CC0 photos (top 1000 facet):",len(sp),flush=True)
    step=max(1,len(sp)//(target*2)); picks=sp[::step]; got=0; genus=collections.Counter()
    for sk in picks:
        if got>=target: break
        if sk in done: got+=1; continue
        d=get(dict(base,speciesKey=sk,limit=20))
        if not d: continue
        for o in d["results"]:
            ms=[m for m in o.get("media",[]) if okmedia(m)]
            if not ms or o.get("genus") and genus[o["genus"]]>=2: continue
            m=ms[0]; genus[o.get("genus")]+=1
            rec={"group":name,"class_hint":cls,"species_key":sk,"gbif_key":o["key"],"scientific":o.get("scientificName"),"species":o.get("species"),
                 "genus":o.get("genus"),"family":o.get("family"),"order":o.get("order"),"cls":o.get("class"),"country":o.get("country"),
                 "image":m["identifier"],"creator":m.get("creator") or m.get("rightsHolder"),"media_license":m["license"],
                 "source_page":m.get("references") or f"https://www.gbif.org/occurrence/{o['key']}","date":o.get("eventDate")}
            open(OUT,"a").write(json.dumps(rec,ensure_ascii=False)+"\n"); got+=1; break
    print(name,"collected",got,flush=True)
