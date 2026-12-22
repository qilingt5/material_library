"""More Library of Congress (keyless) street-art and street-culture photos, paging through results. usage: hh_loc2.py out.json"""
import json, re, sys, time, requests
out=sys.argv[1]; A="/home/user/material_library/assets"
have={json.loads(l).get("pick_id","") for l in open(A+"/manifest.jsonl")}
Q=[("street-art","graffiti Highsmith",(2,3,4,5)),("street-art","mural Highsmith street art",(2,3,4)),("street-art","Wynwood mural Miami Highsmith",(1,2,3)),
("street-art","Art Alley Rapid City graffiti",(1,2)),("street-art","urban mural painted wall Highsmith",(1,2,3)),("street-art","Bushwick Brooklyn mural",(1,)),
("street-culture","skateboard park Highsmith",(1,2)),("street-culture","basketball court city playground Highsmith",(1,)),("street-culture","neon sign city night Highsmith",(1,2)),
("street-culture","street dancers Highsmith",(1,)),("street-culture","lowrider car Highsmith",(1,)),("street-culture","record store vinyl Highsmith",(1,))]
S=requests.Session(); S.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
res=[]; seen={p.split(":",1)[1] for p in have if p.startswith("loc:")}
for cat,q,pages in Q:
    for sp in pages:
        d=None
        for k in range(3):
            try:
                r=S.get("https://www.loc.gov/photos/",params={"q":q,"fo":"json","c":60,"sp":sp,"fa":"online-format:image"},timeout=60)
                if r.status_code==200: d=r.json(); break
                if r.status_code in (400,404): break
                print("status",r.status_code,q,flush=True); time.sleep(20*(k+1))
            except Exception as e: print("err",type(e).__name__,flush=True); time.sleep(8)
        time.sleep(4); n=0
        for it in (d or {}).get("results",[]):
            item=it.get("item",{}); rights=str(item.get("rights_advisory") or item.get("rights_information") or item.get("rights") or "")
            if "no known restrictions" not in rights.lower(): continue
            urls=[u.split("#")[0] for u in it.get("image_url",[])]
            big=[u for u in urls if re.search(r"v\.jpg$",u)]
            if not big or "highsm" not in big[0]: continue
            i=re.sub(r"\D","",str(it.get("id","")).split("item/")[-1])
            if i in seen: continue
            title=str(it.get("title",""))
            if cat=="street-art" and not re.search(r"mural|graffiti|wall art|street art|painted",title,re.I): continue
            seen.add(i); n+=1
            res.append(dict(world=cat,person=cat,src="loc",id=i,title=title[:200],img=big[0],page=it.get("url"),license="No known restrictions (Library of Congress)",artist="Carol M. Highsmith",date=str(item.get("date",""))[:10]))
        print(cat,q,sp,"kept",n,"total",len(res),flush=True); json.dump(res,open(out,"w"))
print("total",len(res))
