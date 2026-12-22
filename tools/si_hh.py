"""Stream Smithsonian Open Access shards (keyless); keep CC0 image records about hip-hop. usage: si_hh.py out.jsonl unit..."""
import sys, json, threading, queue, re, requests
out=sys.argv[1]
RX=re.compile(r"hip[- ]?hop|\brap(per|ping)?\b(?!hael)|\bbreak[- ]?danc|\bb-?boys?\b|\bgraffiti\b|turntabl|boom ?box|disc jockey|\bDJs?\b|beatbox|emcee",re.I)
q=queue.Queue()
for u in sys.argv[2:]:
    for a in "0123456789abcdef":
        for b in "0123456789abcdef": q.put((u,a+b))
lock=threading.Lock(); f=open(out,"a"); cnt=[0,0,0]
def work():
    s=requests.Session(); s.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
    while True:
        try: u,sh=q.get_nowait()
        except queue.Empty: return
        for _ in range(4):
            try:
                r=s.get(f"https://smithsonian-open-access.s3-us-west-2.amazonaws.com/metadata/edan/{u}/{sh}.txt",timeout=120)
                if r.status_code in (200,404): break
            except requests.RequestException: r=None
        if r is None or r.status_code!=200: continue
        for l in r.text.splitlines():
            if not RX.search(l): continue
            try: d=json.loads(l)
            except Exception: continue
            c=d.get("content",{}); dn=c.get("descriptiveNonRepeating",{}); ft=c.get("freetext",{})
            media=[m for m in dn.get("online_media",{}).get("media",[]) if m.get("type")=="Images"]
            hay=d.get("title","")+" | "+" ".join(x["content"] for k in ("topic","objectType","name","notes") for x in ft.get(k,[]))
            if not media or not RX.search(hay): continue
            free=[m for m in media if (m.get("usage") or {}).get("access")=="CC0"]
            with lock:
                if not free: cnt[2]+=1; continue
                cnt[1]+=1
                f.write(json.dumps({"id":d["id"],"unit":d.get("unitCode"),"title":d.get("title",""),"url":dn.get("record_link") or d.get("url"),"media":free[0]["content"],
                  "names":[x["content"] for x in ft.get("name",[])][:3],"date":[x["content"] for x in ft.get("date",[])][:1],
                  "type":[x["content"] for x in ft.get("objectType",[])][:2],"topics":[x["content"] for x in ft.get("topic",[])][:5]},ensure_ascii=False)+"\n"); f.flush()
        with lock:
            cnt[0]+=1
            if cnt[0]%64==0: print("shards",cnt[0],"cc0",cnt[1],"not-cc0",cnt[2],flush=True)
ts=[threading.Thread(target=work) for _ in range(8)]; [t.start() for t in ts]; [t.join() for t in ts]
print("done shards",cnt[0],"cc0",cnt[1],"not-cc0",cnt[2])
