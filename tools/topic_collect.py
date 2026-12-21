"""Collect Met public-domain candidates for topic queries (title search, keyless).
usage: topic_collect.py out.jsonl   -> appends objects with an image, tagged _topic/_q"""
import json, sys, os
import met
Q={
 "conflict":["battle","siege","Napoleon","Waterloo","Civil War","Disasters of War","Miseries of War","Thirty Years War","cavalry","soldiers","warship","naval battle","Revolutionary War","Crimean War","army","Trojan War","retreat from Moscow","surrender","fortress","military camp","war"],
 "mathematics":["geometry","astrolabe","mathematical","Euclid","compass","dividers","slide rule","sundial","polyhedron","Melencolia","perspective","armillary","abacus","quadrant","calculating","astronomy","celestial","globe","astronomical","sextant","protractor","triangle","measuring"],
 "legal":["justice","law","court","judge","trial","lawyer","Daumier","constitution","tribunal","scales","Moses","Solon","Justinian","Themis","treaty","contract","judgment","magistrate","senate","parliament","declaration","testimony"],
}
out=sys.argv[1]; have={}
if os.path.exists(out):
    for l in open(out): r=json.loads(l); have[r["objectID"]]=r
f=open(out,"a")
for topic,qs in Q.items():
    for q in qs:
        r=met.get(met.BASE+"/search",{"q":q,"title":"true","hasImages":"true","isPublicDomain":"true"})
        ids=(r.json().get("objectIDs") or []) if r else []
        n=0
        for i in ids[:90]:
            if i in have: continue
            o=met.obj(i)
            if not o or not o.get("primaryImage"): continue
            o["_topic"]=topic; o["_q"]=q; have[i]=o; f.write(json.dumps(o,ensure_ascii=False)+"\n"); f.flush(); n+=1
        print(topic,q,len(ids),"kept",n,flush=True)
