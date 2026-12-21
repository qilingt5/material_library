"""Collect candidate Met Open Access (CC0) Greek-antiquity records per chronological period."""
import json, os, random, sys
import met
CACHE=sys.argv[1]
PERIODS=[  # key, begin, end, queries, pool-size
 ("01_neolithic_early_bronze",-6000,-2000,["Cycladic","Helladic","Greek"],160),
 ("02_minoan",-3000,-1100,["Minoan"],200),
 ("03_mycenaean",-1600,-1100,["Mycenaean","Helladic","Greek"],160),
 ("04_geometric_dark_age",-1100,-700,["Greek"],200),
 ("05_archaic",-700,-480,["Greek"],300),
 ("06_classical",-480,-323,["Greek"],300),
 ("07_hellenistic",-323,-31,["Greek"],260),
 ("08_roman_greece",-31,400,["Greek","Roman copy of Greek"],240),
]
done={}
if os.path.exists(CACHE):
    for l in open(CACHE): r=json.loads(l); done[r["objectID"]]=r
rng=random.Random(7)
out=open(CACHE,"a")
for key,b,e,qs,pool in PERIODS:
    ids=[]
    for q in qs:
        r=met.get(met.BASE+"/search",{"q":q,"departmentId":13,"hasImages":"true","isPublicDomain":"true","dateBegin":b,"dateEnd":e,"limit":100})
        j=r.json(); got=j.get("objectIDs") or []
        total=j.get("total",0); off=100
        while len(got)<total:
            r=met.get(met.BASE+"/search",{"q":q,"departmentId":13,"hasImages":"true","isPublicDomain":"true","dateBegin":b,"dateEnd":e,"limit":100,"offset":off})
            if not r: break
            g=r.json().get("objectIDs") or []
            if not g: break
            got+=g; off+=100
        ids+=got
    ids=list(dict.fromkeys(ids)); rng.shuffle(ids)
    n=0
    for i in ids:
        if n>=pool: break
        if i in done:
            if done[i]["_period"]==key: n+=1
            continue
        o=met.obj(i)
        if not o or not o.get("isPublicDomain") or not o.get("primaryImageSmall"): continue
        o["_period"]=key
        out.write(json.dumps(o,ensure_ascii=False)+"\n"); out.flush(); done[i]=o; n+=1
    print(key,"ids",len(ids),"pool",n,flush=True)
