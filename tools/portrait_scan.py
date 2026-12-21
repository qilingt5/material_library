"""Find public-domain portraits of registry people in Wellcome Collection and Cleveland Museum of Art (both keyless).
Targets people with no image, plus mathematicians and musicians with fewer than three.
usage: portrait_scan.py out.jsonl"""
import json, re, sys, time, unicodedata, collections, requests
import people_registry as R
ROOT="/home/user/material_library/assets"
S=requests.Session(); S.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
def norm(s): return unicodedata.normalize("NFKD",s or "").encode("ascii","ignore").decode().lower()
have=collections.Counter()
for l in open(ROOT+"/manifest.jsonl"):
    r=json.loads(l)
    if r.get("group")=="people": have[r["person"]]+=1
targets=[n for n,v in R.P.items() if have[n]==0 or (v[0] in ("mathematicians","musicians") and have[n]<3)]
def key(name):
    n=norm(re.sub(r"\(.*?\)","",name)).split()
    return n[-1] if n else ""
def get(url,params):
    for k in range(3):
        try:
            r=S.get(url,params=params,timeout=40)
            if r.status_code==200: return r.json()
        except requests.RequestException: pass
        time.sleep(3*(k+1))
    return None
out=open(sys.argv[1],"w")
for name in targets:
    k=key(name); full=norm(re.sub(r"\(.*?\)","",name)).strip(); found=0
    d=get("https://api.wellcomecollection.org/catalogue/v2/images",{"query":name,"locations.license":"pdm,cc0","include":"source.contributors,source.subjects","pageSize":60})
    cands=[]
    for x in (d or {}).get("results",[]):
        src=x.get("source",{}); title=src.get("title","")
        t=norm(title); subs=[norm(s.get("label","")) for s in src.get("subjects",[])]
        person_subject=any(k in s and (len(full.split())==1 or full.split()[0][:3] in s) for s in subs)
        if not (re.search(rf"\b{re.escape(k)}\b",t) and (person_subject or t.startswith(full) or "portrait" in t)): continue
        loc=x["locations"][0]
        iid=loc["url"].split("/image/")[1].split("/")[0]
        score=(2 if re.match(rf"(portrait of )?{re.escape(full)}\b",t) else 0)+(1 if person_subject else 0)+(1 if re.search(r"engraving|mezzotint|lithograph|photograph|oil painting",t) else 0)-(2 if re.search(r"house|tomb|monument|title ?page|diagram|statue of .* holding|birthplace|instrument|letter|autograph",t) else 0)
        cands.append((score,dict(person=name,src="wellcome",id=iid,title=title,license=loc["license"]["label"],
             artist="; ".join(c.get("agent",{}).get("label","") for c in src.get("contributors",[]))[:120],
             page=f"https://wellcomecollection.org/works/{src.get('id')}",img=f"https://iiif.wellcomecollection.org/image/{iid}/full/!1600,1600/0/default.jpg")))
    for _,c in sorted(cands,key=lambda p:-p[0])[:3]: out.write(json.dumps(c,ensure_ascii=False)+"\n"); found+=1
    time.sleep(0.5)
    d=get("https://openaccess-api.clevelandart.org/api/artworks/",{"q":name,"cc0":1,"has_image":1,"limit":20})
    n=0
    for a in (d or {}).get("data",[]):
        t=norm(a.get("title"))
        if not (full in t or re.match(rf"(portrait of |bust of |head of )?{re.escape(k)}\b",t)): continue
        im=(a.get("images") or {}).get("print") or a["images"]["web"]
        out.write(json.dumps(dict(person=name,src="cma",id=str(a["id"]),title=a["title"],license="CC0 1.0",
            artist="; ".join(c.get("description","") for c in a.get("creators",[]))[:120],page=a.get("url"),img=(a["images"].get("web") or im)["url"],date=a.get("creation_date",""),
            medium=a.get("technique",""),credit=a.get("creditline","")),ensure_ascii=False)+"\n"); found+=1; n+=1
        if n==2: break
    out.flush(); print(f"{name:34s} {found}",flush=True); time.sleep(0.5)
print("targets",len(targets))
