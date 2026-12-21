import sys, os, re, json, hashlib, html, time
import wm
ROOT="/home/user/material_library/assets"
MANI=os.path.join(ROOT,"manifest.jsonl")
WIDTH=1280
OK_LIC=re.compile(r"^(cc0|cc[- ]by(-sa)?[- ]\d|cc[- ]by(-sa)?$|public domain|pd[- ]|pd$|no restrictions|attribution|copyrighted free use)",re.I)
BAD_LIC=re.compile(r"(\bnc\b|-nc|nd\b|-nd|fair use|gfdl$|non-?commercial|no derivatives)",re.I)
# (group, subfolder, category, depth, per_cat, total_cap, min_width)
SOURCES=[l for l in json.load(open(sys.argv[1]))]
only=set(sys.argv[2:])

done={}
if os.path.exists(MANI):
    for l in open(MANI):
        r=json.loads(l); done[r["title"]]=r
def strip(s): return re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>","",s or ""))).strip()
def slug(t):
    t=t[5:] if t.startswith("File:") else t
    base,ext=os.path.splitext(t)
    b=re.sub(r"[^A-Za-z0-9]+","_",base).strip("_")[:90] or "image"
    return b
def subcats(cat):
    out=[];cont={}
    while True:
        d=wm.api(action="query",list="categorymembers",cmtitle=cat,cmtype="subcat",cmlimit="200",**cont)
        if not d: break
        out+=[m["title"] for m in d["query"]["categorymembers"]]
        if "continue" in d: cont=d["continue"]
        else: break
    return out
def files_of(cat,per_cat,minw):
    """yield candidate infos from a category until per_cat accepted"""
    got=0;cont={}
    while got<per_cat:
        d=wm.api(action="query",generator="categorymembers",gcmtitle=cat,gcmtype="file",gcmlimit="50",
                 prop="imageinfo",iiprop="url|size|mime|extmetadata",iiurlwidth=str(WIDTH),
                 iiextmetadatafilter="LicenseShortName|LicenseUrl|Artist|Credit|ImageDescription|ObjectName",**cont)
        if not d or "query" not in d: break
        for p in d["query"]["pages"]:
            ii=(p.get("imageinfo") or [None])[0]
            if not ii: continue
            if ii["mime"] not in ("image/jpeg","image/png"): continue
            if ii["width"]<minw or ii["height"]<minw*0.4: continue
            em=ii.get("extmetadata",{})
            lic=strip(em.get("LicenseShortName",{}).get("value",""))
            if not lic or BAD_LIC.search(lic) or not OK_LIC.search(lic): continue
            yield p["title"],ii,em,lic
            got+=1
            if got>=per_cat: return
        if "continue" in d: cont=d["continue"]
        else: break
def save(group,sub,title,ii,em,lic,srccat):
    if title in done: return False
    url=ii.get("thumburl") if ii["width"]>WIDTH else ii["url"]
    r=wm.get(url,stream=True,min_gap=6.0)
    if not r: return False
    data=r.content
    if len(data)<5000: return False
    ext=".png" if ii["mime"]=="image/png" else ".jpg"
    d=os.path.join(ROOT,group,sub); os.makedirs(d,exist_ok=True)
    name=slug(title)+ext
    if os.path.exists(os.path.join(d,name)): name=slug(title)+"_"+hashlib.md5(title.encode()).hexdigest()[:5]+ext
    path=os.path.join(d,name)
    open(path,"wb").write(data)
    rec={"file":os.path.relpath(path,ROOT),"group":group,"subject":sub,"title":title,
         "source_page":ii.get("descriptionurl"),"source_file":ii["url"],"license":lic,
         "license_url":strip(em.get("LicenseUrl",{}).get("value","")),
         "author":strip(em.get("Artist",{}).get("value",""))[:300],
         "credit":strip(em.get("Credit",{}).get("value",""))[:300],
         "description":strip(em.get("ImageDescription",{}).get("value",""))[:300],
         "orig_width":ii["width"],"orig_height":ii["height"],"bytes":len(data),
         "sha256":hashlib.sha256(data).hexdigest(),"category":srccat}
    with open(MANI,"a") as f: f.write(json.dumps(rec,ensure_ascii=False)+"\n")
    done[title]=rec
    return True
os.makedirs(ROOT,exist_ok=True)
for group,sub,cat,depth,per_cat,cap,minw in SOURCES:
    if only and f"{group}/{sub}" not in only: continue
    have=sum(1 for r in done.values() if r["group"]==group and r["subject"]==sub)
    if have>=cap: print("skip",group,sub,have,flush=True); continue
    n=have
    level=["Category:"+cat]; seen=set(level)
    print("START",group,sub,cat,"have",have,flush=True)
    for dd in range(depth+1):
        nxt=[]
        for c in level:
            if n>=cap: break
            for title,ii,em,lic in files_of(c,per_cat,minw):
                if title in done: continue
                if save(group,sub,title,ii,em,lic,c[9:]): n+=1
                if n>=cap: break
            if dd<depth and n<cap:
                for s in subcats(c):
                    if s not in seen: seen.add(s); nxt.append(s)
        level=nxt
        if n>=cap or not level: break
    print("DONE",group,sub,n,flush=True)
