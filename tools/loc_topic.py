"""Query the Library of Congress Prints & Photographs catalog (keyless JSON) for topic queries.
Keeps 'No known restrictions' items with a large jpg. usage: loc_topic.py out.json"""
import json, re, sys, time, requests
out=sys.argv[1]
Q=[("conflict",q) for q in ["Civil War battlefield photograph","Brady Civil War camp","Gettysburg","Antietam","Fort Sumter","Revolutionary War battle","Battle of Bunker Hill","World War I poster","World War I trenches","World War II poster","ironclad Monitor Merrimac","Spanish-American War","Napoleon battle","Civil War soldiers","Sherman march"]]
Q+=[("mathematics",q) for q in ["mathematics","slide rule","geometry","Euclid","astronomical instruments","abacus","calculating machine","Pythagoras","mathematician","blackboard equations"]]
Q+=[("legal",q) for q in ["Supreme Court","courtroom","Justice scales","Declaration of Independence","Constitutional Convention","Magna Carta","trial lawyers","Lincoln lawyer","Hammurabi code","law book justice"]]
S=requests.Session(); S.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
res=json.load(open(out)) if len(sys.argv)>2 else []
seen={r["id"] for r in res}
for topic,q in Q:
    got=None
    for k in range(4):
        try:
            r=S.get("https://www.loc.gov/photos/",params={"q":q,"fo":"json","c":60,"fa":"online-format:image"},timeout=60)
            if r.status_code==200: got=r.json(); break
            print("status",r.status_code,q,flush=True); time.sleep(20*(k+1))
        except Exception as e: time.sleep(10)
    time.sleep(4)
    if not got: print("skip",q); continue
    n=0
    for it in got.get("results",[]):
        item=it.get("item",{}); rights=str(item.get("rights_advisory") or item.get("rights_information") or "")
        if "no known restrictions" not in rights.lower(): continue
        title=it.get("title","") if isinstance(it.get("title"),str) else str(it.get("title"))
        urls=[u.split("#")[0] for u in it.get("image_url",[])]
        big=[u for u in urls if re.search(r"(v|r)\.jpg$",u)]
        if not big: continue
        big.sort(key=lambda u:(0 if u.endswith("v.jpg") else 1))
        i=re.sub(r"\D","",str(it.get("id","")).split("item/")[-1])
        if i in seen: continue
        seen.add(i); n+=1
        res.append({"topic":topic,"q":q,"id":i,"title":title,"url":it.get("url"),"image":big[0],"date":str(item.get("date",""))[:30],"medium":str(item.get("medium",""))[:60],"notes":str(item.get("notes",""))[:200],"contributors":str(item.get("contributor_names",""))[:100]})
    print(topic,q,len(got.get("results",[])),"kept",n,flush=True)
    json.dump(res,open(out,"w"))
