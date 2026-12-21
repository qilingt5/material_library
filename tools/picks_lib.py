"""Helpers to build picks.json from the three keyless candidate pools (Met cache, Smithsonian topic/art scans, LoC topic json)."""
import json, glob, re
SC="/tmp/claude-0/s/924189800458/scratchpad"
def fix(s):
    try: return s.encode("latin-1").decode("utf-8")
    except Exception: return s
MET={}
for l in open(SC+"/topic_cache.jsonl"):
    r=json.loads(l); MET.setdefault(r["objectID"],r)
for l in open(SC+"/art_cache.jsonl"):
    r=json.loads(l); MET.setdefault(r["objectID"],r)
SI={}
for f in glob.glob(SC+"/sit_*.jsonl")+glob.glob(SC+"/sia_*.jsonl"):
    for l in open(f):
        r=json.loads(l); SI.setdefault(r["id"],r)
LOC={r["id"]:r for r in json.load(open(SC+"/loc_topic.json"))}
def met(i,group,bucket,**kw):
    o=MET[i]; who=o.get("artistDisplayName") or (o.get("culture") or "Unknown maker")+" (maker unknown)"
    return dict(src="met",id=str(i),group=group,bucket=bucket,title=o["title"],artist=who,artist_years=o.get("artistDisplayBio",""),date=o.get("objectDate",""),medium=o.get("medium",""),
        credit=o.get("creditLine",""),page=o["objectURL"],img=o["primaryImage"],type=(o.get("classification") or o.get("objectName") or "").lower(),**kw)
def si(rec,group,bucket,**kw):
    names=[fix(n) for n in rec.get("names",[])]
    who=re.sub(r"\s*[\(,].*$","",names[0]) if names else ""
    return dict(src="si",id=rec["id"],group=group,bucket=bucket,title=re.sub(r"\s+"," ",fix(rec["title"])).strip(),artist=who,date=(rec.get("date") or [""])[0],medium=(rec.get("medium") or [""])[0],
        credit=(rec.get("credit") or [""])[0],page=rec.get("url") or "https://www.si.edu/openaccess",img=rec["media"],unit=(rec.get("unit") or "").lower(),type=(rec.get("type") or [""])[0].lower() if rec.get("type") else "",**kw)
def loc(i,group,bucket,**kw):
    r=LOC[i]
    return dict(src="loc",id=i,group=group,bucket=bucket,title=re.sub(r"\s+"," ",r["title"]).strip(" []"),artist=r.get("contributors","")[:60].strip("[]' "),date=r.get("date",""),medium=r.get("medium",""),
        credit="Library of Congress Prints and Photographs Division",page=r["url"],img=r["image"],type="",**kw)
def si_find(unit=None,topic=None,title_re=None,name_re=None,type_re=None):
    out=[]
    for r in SI.values():
        if unit and (r.get("unit") or "").lower()!=unit: continue
        if topic and topic not in r.get("topic",[]): continue
        if title_re and not re.search(title_re,fix(r["title"]),re.I): continue
        if name_re and not re.search(name_re,fix(" ".join(r.get("names",[]))),re.I): continue
        if type_re and not re.search(type_re," ".join(r.get("type",[])),re.I): continue
        out.append(r)
    return out
def loc_find(q=None,title_re=None,topic=None):
    return [r for r in LOC.values() if (not q or r["q"]==q) and (not topic or r["topic"]==topic) and (not title_re or re.search(title_re,r["title"],re.I))]
