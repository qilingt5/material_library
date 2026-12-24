"""Stream Smithsonian Open Access shards (keyless) for AI/computing and geometry records with CC0 images.
usage: ag_si.py out.jsonl unit [unit ...]"""
import sys, json, re, requests, concurrent.futures as cf
out=sys.argv[1]
T={"ai":re.compile(r"\b(artificial intelligence|perceptron|neural net\w*|robots?|robotics|automaton|automata|chess.playing|computers?|computing|electronic brain|calculating machines?|vacuum tubes?|transistors?|microchips?|silicon (chips?|wafers?)|ENIAC|UNIVAC|microprocessors?|integrated circuits?|microcomputers?|personal computers?|supercomputers?|mainframe|punch(ed)? card|transistor computer|computer components?|deep blue|speech recognition)\b",re.I),
   "geometry":re.compile(r"\b(geometric models?|geometry|polyhedr(on|a|al)|ellipsoid|hyperboloid|paraboloid|conic sections?|klein bottle|m[oö]bius|tessellat\w*|golden section|descriptive geometry|euclid\w*|fractals?|topolog\w*)\b",re.I)}
def rec(d):
    c=d.get("content",{}); dn=c.get("descriptiveNonRepeating",{})
    media=[m for m in dn.get("online_media",{}).get("media",[]) if m.get("type")=="Images" and (m.get("usage") or {}).get("access")=="CC0"]
    if not media: return None
    ft=c.get("freetext",{}); title=d.get("title","")
    hay=title+" | "+" ".join(x["content"] for k in ("topic","objectType","name") for x in ft.get(k,[]))
    hit=[k for k,r in T.items() if r.search(hay)]
    if not hit: return None
    return {"topic":hit,"id":d["id"],"unit":d.get("unitCode"),"title":title,"url":dn.get("record_link") or d.get("url"),"media":media[0]["content"],
        "names":[x["content"] for x in ft.get("name",[])][:4],"date":[x["content"] for x in ft.get("date",[])][:1],
        "type":[x["content"] for x in ft.get("objectType",[])][:2],"credit":[x["content"] for x in ft.get("creditLine",[])][:1]}
S=requests.Session(); S.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
def shard(u):
    for _ in range(4):
        try:
            r=S.get(u,timeout=120)
            if r.status_code==200: break
        except requests.RequestException: pass
    else: return None
    res=[]
    for l in r.content.split(b"\n"):
        if b'"CC0"' not in l: continue
        try: x=rec(json.loads(l))
        except Exception: continue
        if x: res.append(x)
    return res
with open(out,"w") as f, cf.ThreadPoolExecutor(8) as ex:
    for unit in sys.argv[2:]:
        urls=[f"https://smithsonian-open-access.s3-us-west-2.amazonaws.com/metadata/edan/{unit}/{a}{b}.txt" for a in "0123456789abcdef" for b in "0123456789abcdef"]
        n=failed=0
        for res in ex.map(shard,urls):
            if res is None: failed+=1; continue
            for x in res: f.write(json.dumps(x,ensure_ascii=False)+"\n"); n+=1
            f.flush()
        print(unit,n,"failed shards",failed,flush=True)
print("done")
