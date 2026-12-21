"""Harvest CC0 + Quality/Featured images from Commons via CirrusSearch deepcat. Resumable.
usage: commons_cc0.py   (polite: wm.py enforces gaps/backoff)"""
import json, os, re, html, hashlib, sys, wm
ROOT="/home/user/material_library/assets"; MANI=ROOT+"/manifest.jsonl"
# (group, subfolder, deepcat query, cap)
JOBS=[("plants","hazard_terrain",'intitle:swamp incategory:"CC-Zero"',25),
      ("plants","hazard_terrain",'intitle:bog incategory:"CC-Zero"',25),
      ("plants","hazard_terrain",'intitle:marsh incategory:"CC-Zero"',25),
      ("plants","hazard_terrain",'intitle:mangrove incategory:"CC-Zero"',25),
      ("plants","hazard_terrain",'intitle:wetland incategory:"CC-Zero"',25),
      ("animals","birds",'deepcat:"Quality images of birds" incategory:"CC-Zero"',55),
      ("animals","mammals",'deepcat:"Quality images of mammals" incategory:"CC-Zero"',50),
      ("animals","reptiles",'deepcat:"Quality images of reptiles" incategory:"CC-Zero"',15),
      ("animals","amphibians",'deepcat:"Quality images of amphibians" incategory:"CC-Zero"',10),
      ("plants","grasses",'deepcat:"Quality images of Poaceae" incategory:"CC-Zero"',12)]
only=set(sys.argv[1:])
done={}
for l in open(MANI):
    r=json.loads(l); done[r["title"]]=r
def strip(s): return re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>","",s or ""))).strip()
def slug(t):
    t=t[5:] if t.startswith("File:") else t
    return re.sub(r"[^A-Za-z0-9]+","_",os.path.splitext(t)[0]).strip("_")[:90] or "image"
BAD=re.compile(r"(praying|church|car |woman|man |people|portrait|market|wedding|boy|girl|street|building|statue|museum|painting|map)",re.I)
for group,sub,q,cap in JOBS:
    if only and sub not in only: continue
    have=sum(1 for r in done.values() if r["group"]==group and r["subject"]==sub and r.get("commons_cc0"))
    got=0; off=0
    print("JOB",sub,q,flush=True)
    while got+have<cap:
        d=wm.api(action="query",list="search",srsearch=q,srnamespace="6",srlimit="50",sroffset=str(off),format="json")
        hits=[x["title"] for x in (d or {}).get("query",{}).get("search",[])]
        if not hits: break
        off+=50
        hits=[t for t in hits if t not in done and not BAD.search(t)]
        for i in range(0,len(hits),25):
            chunk=hits[i:i+25]
            d=wm.api(action="query",titles="|".join(chunk),prop="imageinfo",iiprop="url|size|mime|extmetadata",iiurlwidth="1600",
                     iiextmetadatafilter="LicenseShortName|LicenseUrl|Artist|Credit|ImageDescription",format="json")
            for p in (d or {}).get("query",{}).get("pages",{}).values() if isinstance((d or {}).get("query",{}).get("pages"),dict) else (d or {}).get("query",{}).get("pages",[]):
                ii=(p.get("imageinfo") or [None])[0]
                if not ii or ii["mime"]!="image/jpeg" or ii["width"]<2000: continue
                em=ii.get("extmetadata",{}); lic=strip(em.get("LicenseShortName",{}).get("value",""))
                if not re.search(r"cc0|cc-zero|public domain dedication",lic,re.I) and not re.search(r"^cc0",lic,re.I): continue
                title=p["title"]
                url=ii.get("thumburl") if ii["width"]>1600 else ii["url"]
                r=wm.get(url,stream=True,min_gap=6.0)
                if not r or len(r.content)<5000: continue
                data=r.content
                d2=os.path.join(ROOT,group,sub); os.makedirs(d2,exist_ok=True)
                path=os.path.join(d2,"cc0_"+slug(title)+".jpg")
                open(path,"wb").write(data)
                rec={"file":os.path.relpath(path,ROOT),"group":group,"subject":sub,"title":title,"source_page":ii.get("descriptionurl"),
                     "source_file":ii["url"],"license":"CC0 1.0","license_url":"https://creativecommons.org/publicdomain/zero/1.0/",
                     "author":strip(em.get("Artist",{}).get("value",""))[:300],"credit":strip(em.get("Credit",{}).get("value",""))[:300],
                     "description":strip(em.get("ImageDescription",{}).get("value",""))[:300],"orig_width":ii["width"],"orig_height":ii["height"],
                     "bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"category":"Commons Quality/Featured + CC-Zero",
                     "source":"Wikimedia Commons (CC0)","commons_cc0":True}
                open(MANI,"a").write(json.dumps(rec,ensure_ascii=False)+"\n"); done[title]=rec; got+=1
                print("got",got,sub,title[:60],flush=True)
                if got+have>=cap: break
            if got+have>=cap: break
    print("DONE",sub,got,flush=True)
