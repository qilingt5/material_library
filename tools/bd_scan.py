"""Keyless search for interior/scene backdrops (library, concert hall, laboratory): Library of Congress,
Wellcome Collection, Cleveland Museum of Art. usage: bd_scan.py out.json"""
import json, re, sys, time, requests
out=sys.argv[1]
Q={"library":["library interior Highsmith reading room books","athenaeum library interior Highsmith","Jefferson Building main reading room Highsmith"],
"concert-hall":["opera house auditorium Highsmith","symphony hall auditorium Highsmith","theatre stage curtain seats Highsmith","orchestra on stage performance photograph"],
"laboratory":["laboratory interior Frances Benjamin Johnston","chemistry class laboratory students Johnston","laboratory apparatus benches interior","Menlo Park laboratory reconstruction Highsmith","observatory interior telescope dome"]}
W={"library":["library interior books shelves","scholar in library"],"concert-hall":["concert","orchestra performing","opera theatre interior"],"laboratory":["chemical laboratory","alchemist laboratory","physics laboratory","chemist working in laboratory"]}
S=requests.Session(); S.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
res=[]; seen={(r["src"],r["id"]) for r in json.load(open(out.replace("bd2","bd")))}
def get(u,p):
    for k in range(3):
        try:
            r=S.get(u,params=p,timeout=60)
            if r.status_code==200: return r.json()
            print("status",r.status_code,u,flush=True); time.sleep(20*(k+1))
        except Exception as e: print("err",type(e).__name__,flush=True); time.sleep(10)
def add(world,src,i,title,img,page,lic,artist="",date=""):
    if (src,i) in seen: return 0
    seen.add((src,i)); res.append(dict(world=world,src=src,id=i,title=title,img=img,page=page,license=lic,artist=artist,date=date)); return 1
for world,qs in [(w,q) for w,q in Q.items() if len(sys.argv)<3 or w==sys.argv[2]]:
    for q in qs:
        d=get("https://www.loc.gov/photos/",{"q":q,"fo":"json","c":40,"fa":"online-format:image"}); time.sleep(4); n=0
        for it in (d or {}).get("results",[]):
            item=it.get("item",{}); rights=str(item.get("rights_advisory") or item.get("rights_information") or item.get("rights") or "")
            if "no known restrictions" not in rights.lower(): continue
            urls=[u.split("#")[0] for u in it.get("image_url",[])]
            big=[u for u in urls if re.search(r"(v|r)\.jpg$",u)]
            if not big: continue
            big.sort(key=lambda u:(0 if u.endswith("v.jpg") else 1))
            i=re.sub(r"\D","",str(it.get("id","")).split("item/")[-1])
            n+=add(world,"loc",i,str(it.get("title",""))[:200],big[0],it.get("url"),"No known restrictions (Library of Congress)",", ".join(it.get("contributor",[])[:1]),str(it.get("date",""))[:10])
            if n>=12: break
        print(world,"loc",q,n,flush=True); json.dump(res,open(out,"w"))
    for q in W[world]:
        d=get("https://api.wellcomecollection.org/catalogue/v2/images",{"query":q,"locations.license":"pdm,cc0","include":"source.contributors","pageSize":30}); n=0
        for it in (d or {}).get("results",[]):
            src=it.get("source",{}); t=src.get("title","")
            if not re.search(r"librar|concert|orchestra|opera|laborator|observator|theatre|music|alchemi|chemist",t,re.I): continue
            n+=add(world,"wellcome",it["id"],t[:200],it["locations"][0]["url"].replace("/info.json","/full/!1600,1600/0/default.jpg"),f"https://wellcomecollection.org/works/{src.get('id')}","Public Domain Mark")
            if n>=14: break
        print(world,"wellcome",q,n,flush=True)
        d=get("https://openaccess-api.clevelandart.org/api/artworks/",{"q":q,"cc0":1,"has_image":1,"limit":20}); n=0
        for it in (d or {}).get("data",[]):
            if not re.search(r"librar|concert|orchestra|laborator|observatory|opera|music",it.get("title",""),re.I): continue
            im=it.get("images") or {}; u=(im.get("print") or im.get("web") or {}).get("url")
            if not u: continue
            n+=add(world,"cma",str(it["id"]),it["title"],u,it["url"],"CC0 1.0",(it.get("creators") or [{}])[0].get("description",""),it.get("creation_date",""))
        print(world,"cma",q,n,flush=True); json.dump(res,open(out,"w"))
print("total",len(res))
