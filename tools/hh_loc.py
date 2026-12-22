"""Library of Congress (keyless) search for hip-hop culture images. usage: hh_loc.py out.json"""
import json, re, sys, time, requests
out=sys.argv[1]
Q={"graffiti-and-street-art":["graffiti Highsmith","graffiti art wall","street art mural Highsmith","spray paint artist","graffiti alley","subway graffiti"],
"breaking":["breakdancing","breakdancers","break dance street performers","hip hop dance"],
"dj-and-sound":["disc jockey turntables","boom box radio street","DJ mixing records"],
"mc-and-performance":["rap music performance","rapper","hip hop","hip hop festival Highsmith"],
"fashion-and-street-life":["sneakers street fashion","youth street corner Bronx","Bronx 1970s street","block party"]}
S=requests.Session(); S.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
res=[]; seen=set()
for cat,qs in Q.items():
    for q in qs:
        d=None
        for k in range(3):
            try:
                r=S.get("https://www.loc.gov/photos/",params={"q":q,"fo":"json","c":60,"fa":"online-format:image"},timeout=60)
                if r.status_code==200: d=r.json(); break
                print("status",r.status_code,q,flush=True); time.sleep(20*(k+1))
            except Exception as e: print("err",type(e).__name__,flush=True); time.sleep(8)
        time.sleep(4); n=0
        for it in (d or {}).get("results",[]):
            item=it.get("item",{}); rights=str(item.get("rights_advisory") or item.get("rights_information") or item.get("rights") or "")
            if "no known restrictions" not in rights.lower(): continue
            urls=[u.split("#")[0] for u in it.get("image_url",[])]
            big=[u for u in urls if re.search(r"(v|r)\.jpg$",u)]
            if not big: continue
            big.sort(key=lambda u:(0 if u.endswith("v.jpg") else 1))
            i=re.sub(r"\D","",str(it.get("id","")).split("item/")[-1])
            if i in seen: continue
            seen.add(i); n+=1
            res.append(dict(world=cat,person=cat,src="loc",id=i,title=str(it.get("title",""))[:200],img=big[0],page=it.get("url"),license="No known restrictions (Library of Congress)",
              artist=", ".join(it.get("contributor",[])[:1]),date=str(item.get("date",""))[:10]))
            if n>=18: break
        print(cat,q,len((d or {}).get("results",[])),"kept",n,flush=True); json.dump(res,open(out,"w"))
print("total",len(res))
