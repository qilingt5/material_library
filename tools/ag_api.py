"""Keyless AI/computing and geometry candidates from The Met, Cleveland, Wellcome and the Library of Congress.
usage: ag_api.py out.json"""
import sys, json, time, re, requests
S=requests.Session(); S.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
def get(u,p=None):
    for k in range(3):
        try:
            r=S.get(u,params=p,timeout=60)
            if r.status_code==200: return r.json()
        except (requests.RequestException,ValueError): pass
        time.sleep(3*(k+1))
    return {}
man=[json.loads(l) for l in open("/home/user/material_library/assets/manifest.jsonl")]
have={m.get("source_page") for m in man}; C=[]; seen=set()
def add(topic,src,i,title,page,img,**kw):
    if not img or page in have or page in seen: return
    seen.add(page); C.append(dict(topic=topic,src=src,id=str(i),title=title,page=page,img=img,**kw)); 
MET="https://collectionapi.metmuseum.org/public/collection/"
for topic,q,pat,n in [("geometry","Perspectiva Corporum Regularium","perspectiva|corporum",30),("geometry","geometry","geometr|euclid",30),("geometry","polyhedron","polyhed|solid",15),
        ("geometry","perspective treatise","perspectiv",20),("ai","automaton","automat|mechanical",20),("ai","robot","robot",12)]:
    ids=(get(MET+"v1.1/search",{"q":q,"hasImages":"true","isPublicDomain":"true","limit":80}).get("objectIDs") or [])[:80]
    got=0
    for i in ids:
        if got>=n: break
        o=get(MET+f"v1/objects/{i}")
        if not o.get("primaryImage") or not re.search(pat,(o.get("title","")+" "+o.get("objectName","")),re.I): continue
        got+=1
        add(topic,"met",i,o["title"],o["objectURL"],o.get("primaryImageSmall") or o["primaryImage"],date=o.get("objectDate",""),artist=o.get("artistDisplayName",""))
    print("met",q,got,flush=True)
for topic,q in [("geometry","geometry"),("geometry","polyhedron"),("geometry","perspective solids"),("geometry","astronomical geometry"),("ai","automaton"),("ai","mechanical figure")]:
    d=get("https://openaccess-api.clevelandart.org/api/artworks/",{"q":q,"cc0":1,"has_image":1,"limit":25})
    for o in d.get("data",[]):
        im=(o.get("images") or {})
        add(topic,"cma",o["id"],o.get("title",""),o.get("url"),(im.get("web") or {}).get("url"),date=o.get("creation_date",""),
            artist="; ".join(c.get("description","") for c in o.get("creators",[]))[:80])
    print("cma",q,len(d.get("data",[])),flush=True)
for topic,q in [("geometry","geometry Euclid"),("geometry","geometrical diagrams"),("geometry","polyhedra"),("geometry","perspective geometry"),("ai","automaton"),("ai","robot"),("ai","computer"),("ai","calculating engine Babbage")]:
    d=get("https://api.wellcomecollection.org/catalogue/v2/images",{"query":q,"locations.license":"pdm,cc-0","pageSize":30})
    for o in d.get("results",[]):
        loc=o["locations"][0]
        add(topic,"wc",o["id"],o.get("source",{}).get("title",""),"https://wellcomecollection.org/works/"+o.get("source",{}).get("id",""),
            loc["url"].replace("/info.json","/full/!1600,1600/0/default.jpg"),date="",artist="",lic=loc.get("license",{}).get("id"))
    print("wc",q,len(d.get("results",[])),flush=True)
for topic,q in [("ai","electronic computer"),("ai","ENIAC"),("ai","robot"),("ai","computer room"),("ai","data processing machines"),("geometry","geometry class"),("geometry","geodesic dome")]:
    d=get("https://www.loc.gov/pictures/search/",{"q":q,"fo":"json","c":60}); n=0
    for o in d.get("results",[]):
        u=(o.get("image") or {}).get("full") or ""
        if not u or "notimg" in u or "grayscale" in u: continue
        if u.startswith("//"): u="https:"+u
        link=o["links"]["item"]; link="https:"+link if link.startswith("//") else link
        add(topic,"loc",o.get("pk"),o.get("title",""),link,u,date=o.get("created_published_date",""),artist=o.get("creator") or ""); n+=1
    print("loc",q,n,flush=True); time.sleep(4)
json.dump(C,open(sys.argv[1],"w"),indent=1); print("done",len(C))
