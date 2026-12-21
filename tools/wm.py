import time, sys, requests
UA={"User-Agent":"MaterialLibraryBot/1.0 (open-license asset collection; polite sequential client)"}
API="https://commons.wikimedia.org/w/api.php"
S=requests.Session(); S.headers.update(UA)
_last=[0.0]
def get(url, params=None, stream=False, min_gap=6.0, tries=12):
    delay=10
    for n in range(tries):
        gap=time.time()-_last[0]
        if gap<min_gap: time.sleep(min_gap-gap)
        _last[0]=time.time()
        try:
            r=S.get(url,params=params,timeout=60,stream=stream)
        except requests.RequestException as e:
            time.sleep(delay); delay=min(delay*2,120); continue
        if r.status_code==200 and (stream or not r.content.startswith(b"You are making too many")):
            return r
        if r.status_code in (429,503) or r.content[:20].startswith(b"You are making"):
            ra=r.headers.get("retry-after"); print('429 wait',ra,delay,file=sys.stderr,flush=True)
            time.sleep(int(ra) if ra and ra.isdigit() else delay); delay=min(delay*2,120); continue
        if r.status_code==404: return None
        time.sleep(delay); delay=min(delay*2,120)
    return None
def api(**p):
    p["format"]="json"; p.setdefault("formatversion","2")
    r=get(API,params=p)
    return r.json() if r else None
