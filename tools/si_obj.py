"""Stream Smithsonian Open Access shards (keyless); keep CC0 images of post-1970 street-culture objects.
usage: si_obj.py out.jsonl unit..."""
import sys, json, threading, queue, re, requests
out=sys.argv[1]
RX=re.compile(r"boom ?box|turntables?\b|record player|headphones?\b|cassette|microphone|sneakers?\b|athletic shoes?|basketball shoes?|skateboard|spray[- ](paint|can)|aerosol can|drum machine|\bsampler\b.*(music|MPC)|\bMPC\b|synthesizer|walkman|phonograph records?|record album|chain necklace|\bmedallion\b|baseball caps?\b|bucket hat|track ?suit|jerseys?\b|basketballs?\b|door[- ]knocker|bamboo earring|graffiti",re.I)
q=queue.Queue()
for u in sys.argv[2:]:
    for a in "0123456789abcdef":
        for b in "0123456789abcdef": q.put((u,a+b))
lock=threading.Lock(); f=open(out,"a"); cnt=[0,0]
def work():
    s=requests.Session(); s.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
    while True:
        try: u,sh=q.get_nowait()
        except queue.Empty: return
        r=None
        for _ in range(4):
            try:
                r=s.get(f"https://smithsonian-open-access.s3-us-west-2.amazonaws.com/metadata/edan/{u}/{sh}.txt",timeout=120)
                if r.status_code in (200,404): break
            except requests.RequestException: r=None
        if r is not None and r.status_code==200:
            for l in r.text.splitlines():
                if '"CC0"' not in l or not RX.search(l): continue
                try: d=json.loads(l)
                except Exception: continue
                c=d.get("content",{}); dn=c.get("descriptiveNonRepeating",{}); ft=c.get("freetext",{})
                hay=d.get("title","")+" | "+" ".join(x["content"] for x in ft.get("objectType",[]))
                if not RX.search(hay): continue
                dates=" ".join(x["content"] for x in ft.get("date",[]))+" "+" ".join(c.get("indexedStructured",{}).get("date",[]))
                years=[int(y) for y in re.findall(r"(?:19|20)\d\d",dates)]
                if not years or max(years)<1970: continue
                free=[m for m in dn.get("online_media",{}).get("media",[]) if m.get("type")=="Images" and (m.get("usage") or {}).get("access")=="CC0"]
                if not free: continue
                with lock:
                    cnt[1]+=1
                    f.write(json.dumps({"id":d["id"],"unit":d.get("unitCode"),"title":d.get("title",""),"url":dn.get("record_link") or d.get("url"),"media":[m["content"] for m in free[:2]],
                      "date":[x["content"] for x in ft.get("date",[])][:1],"type":[x["content"] for x in ft.get("objectType",[])][:2]},ensure_ascii=False)+"\n"); f.flush()
        with lock:
            cnt[0]+=1
            if cnt[0]%64==0: print("shards",cnt[0],"kept",cnt[1],flush=True)
ts=[threading.Thread(target=work) for _ in range(8)]; [t.start() for t in ts]; [t.join() for t in ts]
print("done",cnt)
