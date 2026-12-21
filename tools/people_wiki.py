"""Fill gaps: lead portrait of each person's English Wikipedia article, kept only when the Commons file is public domain / CC0.
Batched (50 titles per call). usage: people_wiki.py [--dry]"""
import json, os, re, sys, io, hashlib, html
import wm
from PIL import Image
import people_registry as R
ROOT="/home/user/material_library/assets"; MANI=ROOT+"/manifest.jsonl"
ALIAS={"Ptolemy (astronomer)":"Ptolemy","Al-Khwarizmi":"Muhammad ibn Musa al-Khwarizmi","Matsuo Basho":"Matsuo Bashō",
 "Lord Kelvin":"William Thomson, 1st Baron Kelvin","Giovanni Pierluigi da Palestrina":"Giovanni Pierluigi da Palestrina",
 "Gottfried Leibniz":"Gottfried Wilhelm Leibniz","Fibonacci":"Fibonacci","Pierre-Simon Laplace":"Pierre-Simon Laplace"}
dry="--dry" in sys.argv
names=list(R.P)
have={}
if os.path.exists(MANI):
    for l in open(MANI):
        r=json.loads(l)
        if r.get("group")=="people": have.setdefault(r["person"],[]).append(r)
titles={n:ALIAS.get(n,n) for n in names}
lead={}
tl=list(titles.items())
for i in range(0,len(tl),40):
    chunk=tl[i:i+40]
    d=wm.api(action="query",prop="pageimages",piprop="name|original",titles="|".join(t for _,t in chunk),redirects=1,pilicense="any",
             **{}) if False else None
    import requests
    r=wm.get("https://en.wikipedia.org/w/api.php",params={"action":"query","format":"json","formatversion":"2","prop":"pageimages","piprop":"name|original","titles":"|".join(t for _,t in chunk),"redirects":1,"pilicense":"any"})
    if not r: continue
    q=r.json()["query"]; red={x["from"]:x["to"] for x in q.get("redirects",[])+q.get("normalized",[])}
    pages={p["title"]:p for p in q["pages"]}
    for n,t in chunk:
        t2=red.get(t,t); t2=red.get(t2,t2); p=pages.get(t2)
        if p and p.get("pageimage"): lead[n]=p["pageimage"]
print("lead images:",len(lead),flush=True)
# licence lookup
info={}
fl=list(lead.items())
for i in range(0,len(fl),40):
    chunk=fl[i:i+40]
    d=wm.api(action="query",prop="imageinfo",iiprop="url|size|extmetadata",iiurlwidth=1600,titles="|".join("File:"+f for _,f in chunk))
    if not d: continue
    for p in d["query"]["pages"]:
        if p.get("imageinfo"): info[p["title"]]=p["imageinfo"][0]
PD=re.compile(r"^(public domain|pd\b|pd-|cc0|cc-zero|no restrictions)",re.I)
def clean(s): return html.unescape(re.sub(r"<[^>]+>","",s or "")).strip()
n_new=0
for person,f in lead.items():
    ii=info.get("File:"+f.replace("_"," ")) or info.get("File:"+f)
    if not ii: print("noinfo",person,f); continue
    em=ii.get("extmetadata",{}); lic=clean(em.get("LicenseShortName",{}).get("value"))
    if not PD.search(lic): print("skip lic",person,"|",lic,"|",f); continue
    if max(ii["width"],ii["height"])<600: print("small",person,f); continue
    if any(x["sha256"] and x.get("source_file")==ii["url"] for x in have.get(person,[])): continue
    if dry: print("OK",person,lic,ii["width"],ii["height"],f); continue
    r=wm.get(ii.get("thumburl") or ii["url"],stream=True)
    if not r: print("dlfail",person); continue
    try: im=Image.open(io.BytesIO(r.content)).convert("RGB")
    except Exception: print("bad",person); continue
    ow,oh=ii["width"],ii["height"]; im.thumbnail((1600,1600)); w,h=im.size
    buf=io.BytesIO(); im.save(buf,"JPEG",quality=88,optimize=True); data=buf.getvalue()
    field,years,y,role=R.P[person]
    slug=re.sub(r"[^a-z0-9]+","_",person.lower()).strip("_")[:50]
    d=f"{ROOT}/people/{field}/{slug}"; os.makedirs(d,exist_ok=True)
    fn=re.sub(r"[^A-Za-z0-9]+","_",os.path.splitext(f)[0])[:60]
    path=f"{d}/commons_{fn}.jpg"; open(path,"wb").write(data)
    author=clean(em.get("Artist",{}).get("value")) or "Unknown"
    rec={"file":os.path.relpath(path,ROOT),"group":"people","subject":person,"title":clean(em.get("ObjectName",{}).get("value")) or f.replace("_"," "),
         "source_page":ii["descriptionurl"],"source_file":ii["url"],"license":lic,"license_url":clean(em.get("LicenseUrl",{}).get("value")),
         "author":author[:120],"credit":clean(em.get("Credit",{}).get("value"))[:200],
         "description":clean(em.get("ImageDescription",{}).get("value"))[:300],"orig_width":ow,"orig_height":oh,"width":w,"height":h,
         "bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"category":"Wikipedia lead image","source":"Wikimedia Commons (public-domain file)",
         "commons_title":"File:"+f.replace("_"," "),"person":person,"person_field":field,"person_years":years,"person_role":role,"era":R.era(y),
         "object_type":"portrait","date_text":clean(em.get("DateTimeOriginal",{}).get("value"))[:40]}
    open(MANI,"a").write(json.dumps(rec,ensure_ascii=False)+"\n"); n_new+=1
    print("saved",person,lic,flush=True)
print("done",n_new)
