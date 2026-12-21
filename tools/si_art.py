"""Stream Smithsonian Open Access shards (keyless); keep CC0 image records matching a topic regex.
usage: si_art.py unit out.jsonl"""
import sys, json, threading, queue, re, requests
unit,out=sys.argv[1],sys.argv[2]
B="https://smithsonian-open-access.s3-us-west-2.amazonaws.com/metadata/edan/"+unit+"/"
T={
 "mathematics":re.compile(r"\b(mathematic\w*|calculat\w*|slide rule|astrolab\w*|abacus|sextant|protractor|planimeter|geometr\w*|theodolite|arithmometer|adding machine|polyhedr\w*|drafting instrument|dividers|pantograph|orrery|armillary|quadrant|logarithm\w*|euclid|algebra\w*|trigonometr\w*|compass|ruler|surveying)\b",re.I),
 "conflict":re.compile(r"\b(battle|siege|civil war|world war|battlefield|soldiers?|army|regiment|trench\w*|warship|artillery|cannon|infantry|cavalry|war poster|war bonds?|munitions|military|veterans?|surrender|fort\b|fortress|bombard\w*|gunboat|ironclad|revolutionary war|armistice)\b",re.I),
 "legal":re.compile(r"\b(supreme court|courtroom|court house|courthouse|judge|justice|lawyer|attorney|constitution\w*|trial|legal|tribunal|law\b|laws\b|jury|verdict|gavel|statute|bill of rights|magna carta|treaty|declaration of independence|lawyers?|legislat\w*|congress|senate|suffrage|amendment)\b",re.I),
}
q=queue.Queue(); [q.put(f"{a}{b}") for a in "0123456789abcdef" for b in "0123456789abcdef"]
lock=threading.Lock(); f=open(out,"a"); cnt=[0,0]
def rec(d):
    c=d.get("content",{}); dn=c.get("descriptiveNonRepeating",{})
    media=[m for m in dn.get("online_media",{}).get("media",[]) if m.get("type")=="Images" and (m.get("usage") or {}).get("access")=="CC0"]
    if not media: return None
    ft=c.get("freetext",{})
    title=d.get("title","")
    topics_txt=" ".join(x["content"] for x in ft.get("topic",[]))+" "+" ".join(x["content"] for x in ft.get("objectType",[]))
    hay=title+" | "+topics_txt
    hit=["art"] if re.search(r"painting|oil on",topics_txt+" "+" ".join(x["content"] for x in ft.get("physicalDescription",[])),re.I) else []
    if not hit: return None
    names=[x["content"] for x in ft.get("name",[])]
    return {"topic":hit,"id":d["id"],"unit":d.get("unitCode"),"title":title,"url":dn.get("record_link") or d.get("url"),
      "media":media[0]["content"],"names":names[:4],"date":[x["content"] for x in ft.get("date",[])][:1],
      "type":[x["content"] for x in ft.get("objectType",[])][:2],"topics":[x["content"] for x in ft.get("topic",[])][:5],
      "medium":[x["content"] for x in ft.get("physicalDescription",[]) if x.get("label")=="Medium"][:1],
      "credit":[x["content"] for x in ft.get("creditLine",[])][:1]}
def work():
    s=requests.Session(); s.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
    while True:
        try: sh=q.get_nowait()
        except queue.Empty: return
        for _ in range(4):
            try:
                r=s.get(B+sh+".txt",timeout=120)
                if r.status_code==200: break
            except requests.RequestException: pass
        else: continue
        for l in r.text.splitlines():
            try: d=json.loads(l)
            except Exception: continue
            x=rec(d)
            with lock:
                cnt[0]+=1
                if x: f.write(json.dumps(x,ensure_ascii=False)+"\n"); f.flush(); cnt[1]+=1
        with lock: print(sh,cnt,flush=True)
ts=[threading.Thread(target=work) for _ in range(6)]; [t.start() for t in ts]; [t.join() for t in ts]
print("done",cnt)
