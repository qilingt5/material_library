"""Search the Carol M. Highsmith Archive (Library of Congress; given to the public by the photographer, "no known restrictions
on publication") for contemporary photographs by topic. usage: photo_loc_scan.py OUT.json     Resumable, one request every 8 s; stops when the server asks for a pause."""
import json, os, re, sys, time, requests
OUT=sys.argv[1]
TOPICS={
 "landscapes":["mountains landscape","desert landscape","canyon","waterfall","lake reflection","coast ocean","prairie grassland","sand dunes","snow mountain","swamp cypress","farm field aerial","red rock formation"],
 "skies-and-weather":["storm clouds","sunset","fog","dawn","rainbow","snow scene","lightning","autumn foliage"],
 "cities":["skyline dusk","skyline night","street scene night","neon sign night","aerial view city","bridge night","harbor","main street"],
 "architecture":["modern architecture building","skyscraper","dome interior","lighthouse","covered bridge","staircase","museum building exterior","old barn","church exterior","ghost town"],
 "interiors":["library interior","theater interior","train station interior","diner interior","hotel lobby","kitchen","living room","church interior","greenhouse","atrium"],
 "food-and-drink":["food","fruit","market vegetables","bakery","peppers","pumpkins","coffee","apples orchard","pie dessert","candy store","seafood oysters","cheese","chocolate","ice cream","barbecue","wine cellar vineyard","citrus"],
 "objects":["antique","tools workshop","musical instruments","boots","bottles","quilt","clock","saddle","lantern lamp","typewriter","carousel horse","chairs","buoys lobster","rope","sign vintage"],
 "materials":["rust","adobe wall","stone wall","wood grain","tile","peeling paint","texture detail","tree bark","petrified wood","ice","seashells beach","cactus closeup","mosaic","stained glass abstract","leaves"],
 "people-at-work":["craftsman workshop","rancher","potter","blacksmith","farmer harvest","weaver","fishing boat","cowboy","glassblower","baker","welder","shrimp boat","carpenter","hands"],
 "transport":["locomotive","highway","railroad tracks","airplane","ship","vintage automobile","sailboat","trolley"],
 "industry-and-energy":["wind turbines","oil refinery","power plant","factory","dam","steel mill","mine","grain elevator","oil pump jack"],
 "science-and-technology":["observatory telescope","laboratory","space rocket","radio telescope","control room","solar panels","supercomputer","microscope","rocket launch pad","spacecraft museum"]}
S=requests.Session(); S.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-license asset collection; polite sequential client)"
st=json.load(open(OUT)) if os.path.exists(OUT) else {"done":[],"files":{}}
for g,qs in TOPICS.items():
    for q in qs:
        if q in st["done"]: continue
        d=None
        for k in range(5):
            try:
                r=S.get("https://www.loc.gov/collections/carol-m-highsmith/",params={"q":q,"fo":"json","c":50,"at":"results"},timeout=60)
                if r.status_code==200: d=r.json(); break
                if r.status_code==429: print("asked to pause",r.headers.get("retry-after"),"- stopping",flush=True); sys.exit(2)
                time.sleep(30*(k+1))
            except Exception as e: time.sleep(15)
        time.sleep(8)
        if not d: print("no answer",q,flush=True); continue
        n=0
        for it in d.get("results") or []:
            i=it.get("item") or {}; ids=" ".join(i.get("digital_id") or []); m=re.search(r"highsm[ .](\d+)",ids)
            if not m or "no known restrictions" not in str(i.get("rights_advisory") or i.get("rights_information") or "").lower(): continue
            no=m.group(1)
            if no in st["files"]: continue
            st["files"][no]=dict(group=g,query=q,title=str(it.get("title")),date=str(i.get("created_published_date") or i.get("date") or ""),page=(it.get("id") or "").replace("http:","https:"),notes=i.get("notes") or [],place=[p.get("title") for p in i.get("place") or []],
                thumb=f"https://tile.loc.gov/storage-services/service/pnp/highsm/{int(no)//100*100:05d}/{no}r.jpg",tif=f"https://tile.loc.gov/storage-services/master/pnp/highsm/{int(no)//100*100:05d}/{no}a.tif",images=[u.split('#')[0] for u in it.get("image_url") or []][:4]); n+=1
        st["done"].append(q); json.dump(st,open(OUT,"w"),ensure_ascii=False); print(g,q,n,len(st["files"]),flush=True)
print("finished")
