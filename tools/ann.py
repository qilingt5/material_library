# usage: ann.py  < lines "n|score|class|subject|features|tags"
import json, sys, os
A="/home/user/material_library/assets"
files=json.load(open("" + os.path.dirname(os.path.abspath(__file__)) + "/batch.json"))
n=0
with open(A+"/annotations.jsonl","a") as out:
    for line in sys.stdin:
        line=line.strip()
        if not line: continue
        p=[x.strip() for x in line.split("|")]
        i=int(p[0])-1
        out.write(json.dumps({"file":files[i],"score":float(p[1]),"class":p[2],"subject":p[3],"features":p[4],"tags":[t.strip() for t in p[5].split(",")] if len(p)>5 else []},ensure_ascii=False)+"\n"); n+=1
print("saved",n)
