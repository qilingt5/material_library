"""Stream Smithsonian Open Access shards (no key), keep CC0 image records whose sitter/title is in people_registry.
usage: si_stream.py unit out.jsonl"""
import sys, json, io, threading, queue, requests
import si_scan_lib as L
unit,out=sys.argv[1],sys.argv[2]
B="https://smithsonian-open-access.s3-us-west-2.amazonaws.com/metadata/edan/"+unit+"/"
q=queue.Queue(); [q.put(f"{a}{b}") for a in "0123456789abcdef" for b in "0123456789abcdef"]
lock=threading.Lock(); f=open(out,"a"); cnt=[0,0]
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
            rec=L.match(d)
            with lock:
                cnt[0]+=1
                if rec: f.write(json.dumps(rec,ensure_ascii=False)+"\n"); f.flush(); cnt[1]+=1
        with lock: print(sh,cnt,flush=True)
ts=[threading.Thread(target=work) for _ in range(6)]; [t.start() for t in ts]; [t.join() for t in ts]
print("done",cnt)
