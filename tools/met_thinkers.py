"""Add portraits of Greek thinkers/poets/rulers (CC0, Met) to the cache, tagged with the period of the person depicted."""
import json, sys, os
import met
CACHE=sys.argv[1]
PERSON_PERIOD={"Homer":"04_geometric_dark_age","Socrates":"06_classical","Plato":"06_classical","Aristotle":"06_classical","Pericles":"06_classical",
 "Demosthenes":"06_classical","Euripides":"06_classical","Sophocles":"06_classical","Hippocrates":"06_classical","Thucydides":"06_classical","Herodotus":"06_classical",
 "Alexander the Great":"07_hellenistic","Epicurus":"07_hellenistic","Menander":"07_hellenistic","Euclid":"07_hellenistic","Zeno":"07_hellenistic","philosopher":"07_hellenistic","Ptolemy":"07_hellenistic","Cleopatra":"07_hellenistic"}
have={json.loads(l)["objectID"] for l in open(CACHE)} if os.path.exists(CACHE) else set()
out=open(CACHE,"a")
for q,per in PERSON_PERIOD.items():
    for i in met.search(q):
        if i in have: continue
        o=met.obj(i)
        if not o or not o.get("isPublicDomain") or not o.get("primaryImageSmall"): continue
        o["_period"]=per; o["_thinker"]=q; have.add(i)
        out.write(json.dumps(o,ensure_ascii=False)+"\n"); out.flush()
    print(q,flush=True)
