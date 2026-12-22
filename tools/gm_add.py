"""Add the reviewed source images for the modern Greek series to assets/greek/. usage: gm_add.py stagedir"""
import json, sys, os, re, hashlib, shutil
from PIL import Image
A="/home/user/material_library/assets"; D=sys.argv[1]; I=json.load(open(D+"/index.json"))
# stage number: period, object_type, score, subject, features, tags
P={
1:("05_archaic","sculpture",8.5,"Marble head of a sphinx (c. 540-520 BCE)","Archaic smile, braided hair and tall headdress against a grey studio ground",["head","sphinx","archaic-smile"]),
2:("06_classical","sculpture",8,"Head of a kore, Amorgos (c. 480-460 BCE)","Weathered marble head of a young woman, frontal, soft studio light",["head","woman","kore"]),
3:("07_hellenistic","sculpture",9,"Head of a woman (Greek, 400-200 BCE)","Calm idealised marble face and neck, clean dark-to-light ground",["head","woman","calm"]),
5:("07_hellenistic","sculpture",9,"Head of a woman (Hellenistic, 300-200 BCE)","Tilted marble head with gathered hair, strong modelling",["head","woman"]),
6:("07_hellenistic","sculpture",9,"Head of Alexander the Great (c. 300-200 BCE)","Youthful marble portrait with swept hair, turned gaze",["head","portrait","Alexander"]),
7:("06_classical","sculpture",8,"Head of a youth, Severe style (c. 470 BCE)","Grey marble head with cap-like hair on a plinth",["head","youth","severe-style"]),
14:("08_roman_greece","sculpture",9,"Head of Aphrodite (Roman, c. 100-200 CE)","Marble head with knotted hair, symmetrical and serene",["head","Aphrodite","Roman"]),
15:("07_hellenistic","bronze",8,"Head of Herakles refashioned as a weight (c. 300-200 BCE)","Green-patinated bronze bearded bust with curled hair",["bust","Herakles","bronze"]),
23:("08_roman_greece","sculpture",8.5,"Head of Apollo (Roman Imperial)","Marble head with centre-parted waves, mounted on a stand",["head","Apollo","Roman"]),
32:("07_hellenistic","bronze",8.5,"Box mirror lid with the head of Athena (c. 330-270 BCE)","Turquoise-patinated relief profile with crested helmet",["Athena","relief","profile"]),
38:("06_classical","coins",9,"Athenian tetradrachm: Athena and owl (480-449 BCE)","Both faces of a silver coin, helmeted profile and owl",["coin","owl","Athena"]),
40:("06_classical","coins",8.5,"Athenian tetradrachm: Athena and owl (449-407 BCE)","Both faces of a silver coin, crisp relief",["coin","owl","Athena"]),
46:("09_reception","photograph",8,"Western portico of the Parthenon (photograph, 1882)","Deep perspective down a colonnade in raking light",["photograph","Parthenon","columns"]),
48:("09_reception","photograph",8,"The Parthenon (photograph, 1852)","Early photograph of the temple above fallen blocks",["photograph","Parthenon"]),
52:("09_reception","photograph",7.5,"View of the Acropolis (photograph, c. 1880s)","Sepia view of the rock and temple of Hephaistos",["photograph","Acropolis"]),
57:("09_reception","photograph",7,"Temple of Athena Nike (photograph, c. 1850s-60s)","Small Ionic temple on its bastion, mounted print",["photograph","temple","Ionic"]),
77:("09_reception","prints_drawings",7.5,"Socrates, outline bust (line engraving)","Clean outline bust of a bearded man, lettered 'Socrate'",["print","Socrates","portrait","bust"]),
79:("09_reception","prints_drawings",9,"Socrates, bust after Rubens (engraving by P. Pontius, 1638)","Powerful bearded head on a pedestal, deep cross-hatching",["print","Socrates","portrait","bust"]),
80:("09_reception","prints_drawings",9,"Socrates in profile after Raphael (engraving by D. Cunego, 1783)","Draped profile figure, fine clean line work",["print","Socrates","portrait","profile"]),
87:("09_reception","prints_drawings",7,"Plato discussing philosophy in the garden of the Academy (etching)","Tall scene of figures gathered under trees",["print","Plato","dialogue","companions"]),
88:("09_reception","prints_drawings",7,"Plato and his disciples at Cape Sounion (engraving, 1817)","Temple on a headland over the sea, dramatic sky",["print","Plato","temple","landscape"]),
91:("09_reception","prints_drawings",9,"The School of Athens (engraving after Raphael)","Vaulted hall filled with philosophers around Plato and Aristotle",["print","School of Athens","Plato","Aristotle","group"]),
94:("09_reception","prints_drawings",7.5,"Twenty portraits of ancient thinkers (engraving by J.W. Cook)","Grid of small busts, usable as a gallery sheet",["print","portrait","bust","philosophers"]),
100:("09_reception","prints_drawings",8,"Aristotle (stipple engraving by A. Tardieu)","Frontal bust in a soft oval, much white space",["print","Aristotle","portrait","bust"]),
101:("09_reception","prints_drawings",8,"Aristotle in profile after Rubens (line engraving)","Profile relief head lettered 'Aristoteles'",["print","Aristotle","portrait","profile"]),
103:("09_reception","prints_drawings",9,"Aristotle after Raphael (etching by P. Fidanza)","Bearded three-quarter bust with intent gaze",["print","Aristotle","portrait","bust"]),
109:("09_reception","prints_drawings",8,"Archimedes after Raphael (line engraving)","Bowed head seen from above, absorbed in work",["print","Archimedes","portrait","geometry"]),
113:("09_reception","prints_drawings",8.5,"Diogenes after Raphael (line engraving)","Close bearded head in warm sepia",["print","Diogenes","portrait"]),
122:("09_reception","prints_drawings",8.5,"Pythagoras after Raphael (etching by P. Fidanza)","Bowed head over a book, strong shadow",["print","Pythagoras","portrait","geometry"]),
124:("09_reception","prints_drawings",8,"Pythagoras, bust (line engraving by B. Bartoccini)","Frontal bearded bust, crisp and light",["print","Pythagoras","portrait","bust"]),
125:("09_reception","prints_drawings",9,"Pythagoras after Raphael (engraving by D. Cunego, 1782)","Large bowed bearded head, fine line shading",["print","Pythagoras","portrait"]),
159:("09_reception","prints_drawings",7.5,"Diogenes holding a lantern (engraving, 1750-69)","Half-length figure in an oval with lantern",["print","Diogenes","portrait","lantern"]),
}
SRC={"cma":("The Cleveland Museum of Art Open Access","https://creativecommons.org/publicdomain/zero/1.0/"),
     "wc":("Wellcome Collection","https://creativecommons.org/publicdomain/mark/1.0/"),
     "met":("The Metropolitan Museum of Art Open Access","https://creativecommons.org/publicdomain/zero/1.0/")}
def slug(s): return re.sub(r"[^A-Za-z0-9]+","_",s).strip("_")[:48]
have={json.loads(l)["file"] for l in open(A+"/manifest.jsonl")}; n=0; out={}
with open(A+"/manifest.jsonl","a") as M, open(A+"/annotations.jsonl","a") as N:
    for k,(per,typ,score,subj,feat,tags) in P.items():
        c=I[str(k)]; rel=f"greek/{per}/{typ}/{c['src']}_{slug(c['id'])}_{slug(subj.split('(')[0])}.jpg"; out[str(k)]=rel
        if rel in have: continue
        os.makedirs(os.path.dirname(f"{A}/{rel}"),exist_ok=True); shutil.copyfile(f"{D}/{k:03d}.jpg",f"{A}/{rel}")
        data=open(f"{A}/{rel}","rb").read(); w,h=Image.open(f"{A}/{rel}").size; name,lurl=SRC[c["src"]]
        lic="Public Domain Mark" if c.get("lic")=="pdm" else "CC0 1.0"
        M.write(json.dumps({"file":rel,"group":"greek","subject":per,"title":c["title"],"source_page":c["page"],"source_file":c["img"],"license":lic,"license_url":lurl,
            "author":c.get("artist") or "Unidentified maker","credit":name,"description":c["title"][:300],"orig_width":c["orig_width"],"orig_height":c["orig_height"],
            "width":w,"height":h,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"category":name,"source":name,"period":per,"object_type":typ,
            "culture":c.get("culture",""),"date_text":c.get("date",""),"begin_year":c.get("begin"),"classification":c.get("kind",""),"medium":""},ensure_ascii=False)+"\n")
        N.write(json.dumps({"file":rel,"score":float(score),"class":f"greek/{per}/{'portrait' if typ=='prints_drawings' and 'portrait' in tags else typ}","subject":subj,"features":feat,"tags":tags},ensure_ascii=False)+"\n")
        n+=1
json.dump(out,open(D+"/added.json","w")); print("added",n)
