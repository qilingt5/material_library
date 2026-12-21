"""Query the Library of Congress Prints & Photographs catalog (keyless JSON) for registry people with few images.
Keeps items with 'No known restrictions' whose title names the person. usage: loc_scan.py out.json [maxhave]"""
import json, re, sys, time, unicodedata, collections, requests
import people_registry as R
out=sys.argv[1]; maxhave=int(sys.argv[2]) if len(sys.argv)>2 else 2
have=collections.Counter()
for l in open("/home/user/material_library/assets/manifest.jsonl"):
    r=json.loads(l)
    if r.get("group")=="people": have[r["person"]]+=1
def norm(s): return re.sub(r"[^a-z ]","",unicodedata.normalize("NFKD",s).encode("ascii","ignore").decode().lower())
Q={"Ptolemy (astronomer)":"Ptolemy astronomer","Al-Khwarizmi":None,"Lord Kelvin":"Lord Kelvin William Thomson","Matsuo Basho":"Basho","Giovanni Pierluigi da Palestrina":"Palestrina",
   "Mark Twain":None,"Hippocrates":"Hippocrates"}
S=requests.Session(); S.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
res=json.load(open(out)) if len(sys.argv)>3 else {}
for p in R.P:
    if have[p]>maxhave or p in res: continue
    q=Q.get(p,p)
    if not q: continue
    last=norm(p.split()[-1]) if "(" not in p else norm(p.split()[0])
    got=None
    for k in range(4):
        try:
            r=S.get("https://www.loc.gov/photos/",params={"q":q,"fo":"json","c":40,"fa":"online-format:image"},timeout=60)
            if r.status_code==200: got=r.json(); break
            print("status",r.status_code,p,flush=True); time.sleep(20*(k+1))
        except Exception as e: time.sleep(10)
    time.sleep(4)
    if not got: print("skip",p); continue
    keep=[]
    for it in got.get("results",[]):
        item=it.get("item",{}); rights=str(item.get("rights_advisory") or item.get("rights_information") or "")
        title=it.get("title","") if isinstance(it.get("title"),str) else str(it.get("title"))
        if "no known restrictions" not in rights.lower(): continue
        if last not in norm(title): continue
        urls=[u.split("#")[0] for u in it.get("image_url",[]) if u.endswith(("jpg",)) or ".jpg#" in u]
        big=[u for u in urls if re.search(r"(v|r)\.jpg$",u)]
        if not big: continue
        big.sort(key=lambda u:(0 if u.endswith("v.jpg") else 1)); 
        dm=re.search(r"w=(\d+)",[u for u in it.get("image_url",[]) if u.startswith(big[0])][0]); 
        keep.append({"person":p,"title":title,"url":it.get("url"),"image":big[0],"date":str(item.get("date",""))[:30],"medium":str(item.get("medium",""))[:60],
                     "notes":str(item.get("notes",""))[:200],"contributors":str(item.get("contributor_names",""))[:100],"id":re.sub(r"\D","",str(it.get("id","")).split("item/")[-1])})
    res[p]=keep; print(p,len(got.get("results",[])),"->",len(keep),flush=True)
    json.dump(res,open(out,"w"))
