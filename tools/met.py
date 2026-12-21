import time, json, sys, requests
S=requests.Session(); S.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
BASE="https://collectionapi.metmuseum.org/public/collection/v1.1"
OBJ="https://collectionapi.metmuseum.org/public/collection/v1/objects/"
_last=[0.0]
def get(url,params=None,gap=0.25,tries=6,stream=False):
    d=2
    for _ in range(tries):
        w=gap-(time.time()-_last[0])
        if w>0: time.sleep(w)
        _last[0]=time.time()
        try: r=S.get(url,params=params,timeout=60,stream=stream)
        except requests.RequestException: time.sleep(d); d*=2; continue
        if r.status_code==200: return r
        if r.status_code==404: return None
        if r.status_code in (403,429,503):
            time.sleep(int(r.headers.get("retry-after",d)) if str(r.headers.get("retry-after","")).isdigit() else d); d=min(d*2,60); continue
        time.sleep(d); d*=2
    return None
def search(q,dept=13,limit=100):
    ids=[];off=0
    while True:
        r=get(BASE+"/search",{"q":q,"departmentId":dept,"hasImages":"true","isPublicDomain":"true","limit":limit,"offset":off})
        if not r: break
        j=r.json(); ids+=j.get("objectIDs") or []
        if len(ids)>=j.get("total",0) or not j.get("objectIDs"): break
        off+=limit
    return ids
def obj(i):
    r=get(OBJ+str(i)); return r.json() if r else None
if __name__=="__main__":
    for q in sys.argv[1:]:
        ids=search(q); print(q,len(ids),flush=True)
