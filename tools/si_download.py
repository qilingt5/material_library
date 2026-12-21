"""Add reviewed Smithsonian Open Access (CC0) portraits from the staging dir to assets/people and the manifest.
usage: si_download.py stage_dir idx,idx,..."""
import json, os, re, sys, hashlib, io
from PIL import Image
import people_registry as R
ROOT="/home/user/material_library/assets"; MANI=ROOT+"/manifest.jsonl"
st=sys.argv[1]; keep=[int(x) for x in sys.argv[2].split(",")]
meta={m["idx"]:m for m in json.load(open(st+"/meta.json"))}
done={json.loads(l).get("si_id") for l in open(MANI)}
def slug(t): return re.sub(r"[^a-z0-9]+","_",t.lower()).strip("_")[:50] or "x"
UNIT={"LOC":"Library of Congress Prints and Photographs Division","NPG":"National Portrait Gallery","CHNDM":"Cooper Hewitt, Smithsonian Design Museum","HMSG":"Hirshhorn Museum and Sculpture Garden","NMAA":"National Museum of Asian Art","NMAH":"National Museum of American History","SAAM":"Smithsonian American Art Museum"}
n=0
for i in keep:
    m=meta[i]
    if m["id"] in done or ("loc:"+m["id"]) in done: continue
    person=m["person"]; field,years,y,role=R.P[person]
    im=Image.open(f"{st}/{i:03d}.jpg").convert("RGB"); ow,oh=im.size; im.thumbnail((1600,1600)); w,h=im.size
    buf=io.BytesIO(); im.save(buf,"JPEG",quality=88,optimize=True); data=buf.getvalue()
    d=f"{ROOT}/people/{field}/{slug(person)}"; os.makedirs(d,exist_ok=True)
    title=re.sub(r"\s+"," ",m["title"]).strip()
    pre="loc" if m["unit"]=="LOC" else "si"
    path=f"{d}/{pre}_{m['unit'].lower()}_{i:03d}_{slug(title)}.jpg" if pre=="si" else f"{d}/loc_{m['id']}_{slug(title)}.jpg"; open(path,"wb").write(data)
    who=", ".join(re.sub(r",? *(\d{1,2} \w{3} )?\d{4}.*$","",a).strip() for a in m["artist"]) or "Unidentified maker"
    unit=UNIT.get(m["unit"],m["unit"])
    rec={"file":os.path.relpath(path,ROOT),"group":"people","subject":person,"title":title,"source_page":m["url"] or "https://www.si.edu/openaccess",
         "source_file":m["media"],"license":("No known restrictions (Library of Congress)" if pre=="loc" else "CC0 1.0"),"license_url":("https://www.loc.gov/rr/print/res/rights.html" if pre=="loc" else "https://creativecommons.org/publicdomain/zero/1.0/"),"author":who,
         "credit":(m["credit"] or [unit])[0],"description":", ".join(x for x in [title]+(m["date"] or [])+(m["medium"] or []))[:300],
         "orig_width":ow,"orig_height":oh,"width":w,"height":h,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),
         "category":"Smithsonian, "+unit,"source":("Library of Congress Prints & Photographs" if pre=="loc" else "Smithsonian Open Access"),"si_id":(("loc:"+m["id"]) if pre=="loc" else m["id"]),"person":person,"person_field":field,
         "person_years":years,"person_role":role,"era":R.era(y),"object_type":(m["type"] or [""])[0],"date_text":(m["date"] or [""])[0]}
    with open(MANI,"a") as f: f.write(json.dumps(rec,ensure_ascii=False)+"\n")
    n+=1
print("added",n)
