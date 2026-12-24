"""Add the reviewed AI and geometry images to assets/{ai,geometry}/. usage: ag_add.py stagedir"""
import json, sys, os, re, hashlib, shutil
from PIL import Image
A="/home/user/material_library/assets"; D=sys.argv[1]; I=json.load(open(D+"/index.json"))
# stage number | score | domain/theme/form | features | extra tags
PICKS="""
12|8.5|ai/automata/object|Jewelled gold frog automaton on a soft grey ground|mechanism,gold
14|7.5|ai/automata/object|Enamelled pair-case watch with automaton figures|mechanism,watch
16|8.5|ai/automata/object|Gilt lion automaton clock on an ebony base|mechanism,clock
17|8.5|ai/automata/object|Gilt eagle automaton clock on an ebony base|mechanism,clock
19|9|ai/automata/object|Gold triumphal chariot automaton with horses and figures|mechanism,procession
20|8|ai/automata/object|Reclining gilt figure on an ebony automaton clock|mechanism,clock
21|8|ai/automata/object|Ornate chariot automaton with clock dial|mechanism,clock
23|9|ai/automata/object|Silver-gilt Diana riding a stag, a moving table automaton|mechanism,silver
46|9|ai/automata/manuscript|Manuscript painting of al-Jazari's peacock washing machine, an early programmed device|al-jazari,engineering-drawing
345|9|ai/automata/object|Wooden clockwork friar, standing, against a dark ground|mechanism,figure
346|8|ai/automata/object|Mechanical crawling doll with exposed clockwork (patent model)|mechanism,patent-model
348|8|ai/calculating-machines/object|Brass calculating machine with rows of numbered wheels|mechanism,brass
352|8|ai/calculating-machines/object|Upright calculating machine with keys on a blue ground|mechanism
355|8.5|ai/calculating-machines/object|Brass calculating engine with gears and drums|mechanism,brass
356|9|ai/calculating-machines/object|Pinwheel arithmometer on a wooden base, white ground|mechanism
358|8|ai/calculating-machines/object|Multi-drum calculating machine on a wooden stand|mechanism,drums
359|7.5|ai/calculating-machines/object|Cylindrical rotating mathematical table with printed scale|table
370|9|ai/robots-and-thinking-machines/photograph|Cray-1 supercomputer column with exposed wiring under blue gallery light|supercomputer,wiring
372|9|ai/robots-and-thinking-machines/object|Robonaut humanoid robot torso with gold visor on black|humanoid,robot
115|8|ai/robots-and-thinking-machines/photograph|Engineer operating the 'radio robot' apparatus in a study|history,apparatus
126|7.5|ai/robots-and-thinking-machines/photograph|Silver robot figure with shield on display|robot,sculpture
70|7.5|ai/robots-and-thinking-machines/photograph|Hand moving a piece on a Boris Diplomat electronic chess computer|chess,human-machine
138|7.5|ai/computer-rooms/photograph|Operator working at tape cabinets and consoles|operator,tape
139|7.5|ai/computer-rooms/photograph|Staff among mainframe units and card equipment|mainframe,teamwork
142|8.5|ai/computer-rooms/photograph|Wide-angle computer room with large tape reels in the foreground|mainframe,tape
143|7.5|ai/computer-rooms/photograph|Team gathered around line printers in a computer room|teamwork,printer
146|7|ai/computer-rooms/photograph|Empty computer hall with raised floor and ceiling lights|empty-room,backdrop
148|8.5|ai/computer-rooms/photograph|Operator at a mainframe console surrounded by cabinets|mainframe,operator
158|7.5|ai/computer-rooms/photograph|Colour view of a training room with rows of early desktop computers|classroom,training
163|8|ai/computer-rooms/photograph|Long rows of operators at computer terminals seen from above|teamwork,scale
169|8|ai/computer-rooms/photograph|Group of men examining punched cards beside computing equipment|punch-card,discussion
173|7.5|ai/computer-rooms/photograph|Operator at a control desk full of instruments|control-room
186|7.5|ai/computer-rooms/photograph|Deep view of a data collection hall with consoles|control-room,backdrop
188|7.5|ai/computer-rooms/photograph|Person inside a curved remote-manipulator simulator|simulator,research
0|9.5|geometry/historic-prints/print|Jamnitzer's engraving of two intricate star polyhedra on stands (Perspectiva Corporum Regularium)|jamnitzer,polyhedron,perspective
1|8|geometry/historic-prints/print|Allegorical figure of Geometry with compass and square|allegory
5|8.5|geometry/historic-prints/print|Geometry personified measuring a globe among instruments|allegory,globe
7|8|geometry/historic-prints/print|Page of plane-geometry diagrams from a Spanish treatise|diagram,treatise
10|7|geometry/historic-prints/print|Plate showing how shadows are constructed on columns|diagram,architecture
24|7|geometry/historic-prints/print|Tarocchi card of Geometry, a seated figure with shapes|allegory,tarocchi
50|7.5|geometry/historic-prints/print|Putti surveying and drawing fortification plans|allegory,surveying
57|7|geometry/historic-prints/print|Academy scene of scholars studying with models and drawings|academy,group
8|9|geometry/ancient-polyhedra/object|Green faience twenty-sided die with incised letters|icosahedron,artifact
9|9|geometry/ancient-polyhedra/object|Dark greenstone twenty-sided die with incised letters|icosahedron,artifact
265|8|geometry/polyhedron-models/object|Card polyhedron with triangular and square faces on blue|polyhedron,model
266|7|geometry/polyhedron-models/object|Card cube on a blue ground|cube,model
267|7.5|geometry/polyhedron-models/object|Card polyhedron, low dome form, on blue|polyhedron,model
269|7.5|geometry/polyhedron-models/object|Truncated card polyhedron on blue|polyhedron,model
270|8.5|geometry/polyhedron-models/object|Many-faced near-spherical card polyhedron|polyhedron,model
282|8.5|geometry/polyhedron-models/object|Near-spherical polyhedron of squares and triangles|polyhedron,model
285|8|geometry/polyhedron-models/object|Faceted card solid with mixed polygon faces|polyhedron,model
292|8|geometry/polyhedron-models/object|Large card polyhedron with square and triangle bands|polyhedron,model
298|8|geometry/polyhedron-models/object|Card solid with pentagonal faces|polyhedron,model
305|9|geometry/polyhedron-models/object|Open wooden-rod stellated polyhedron on grey|stellated,wireframe
303|9|geometry/polyhedron-models/object|Turquoise and white twisted ring polyhedron|polyhedron,colour
273|9|geometry/polyhedron-models/object|Coloured open card compound of intersecting frames|compound,colour
283|9|geometry/polyhedron-models/object|Multicolour stellated compound model|compound,colour
307|8|geometry/polyhedron-models/object|White many-triangle geodesic solid|geodesic,model
280|8|geometry/polyhedron-models/object|Solid wooden truncated polyhedron|wood,model
320|7|geometry/polyhedron-models/object|Card tetrahedron on blue|tetrahedron,model
324|8|geometry/polyhedron-models/object|Card icosahedron-type solid on blue|icosahedron,model
326|8|geometry/polyhedron-models/object|Card solid of hexagons and pentagons|polyhedron,model
331|8|geometry/polyhedron-models/object|Triangulated near-spherical card solid|polyhedron,model
302|8.5|geometry/surface-models/object|Translucent intersecting quarter-surfaces on blue|surface,section
304|7.5|geometry/surface-models/object|Clear plastic spherical octant model|surface,transparent
309|8.5|geometry/surface-models/object|Interlocking card arcs forming a curved solid|surface,curves
271|7.5|geometry/surface-models/object|Card model of intersecting curved surfaces|surface,section
281|8|geometry/surface-models/object|Spiralling card surface model|surface,spiral
294|8|geometry/surface-models/object|Card dome with star-shaped internal sections|surface,section
321|7.5|geometry/surface-models/object|Small card solid of crossed discs|surface,section
340|8|geometry/surface-models/object|Brown intersecting ellipse sections|surface,ellipse
317|9|geometry/surface-models/object|Stacked coloured discs modelling a Riemann surface|riemann,colour
342|9|geometry/surface-models/object|Layered coloured Riemann surface on a stand|riemann,colour
327|8|geometry/surface-models/object|Three painted spheres on a base, a Riemann surface set|riemann,sphere
336|8.5|geometry/surface-models/object|Painted spheres and colour grid demonstrating a mapping|riemann,mapping
272|8|geometry/descriptive-geometry/object|Hinged folding model with projection lines|projection,teaching
295|7.5|geometry/descriptive-geometry/object|Folding card showing representation of a line by projections|projection,teaching
330|7.5|geometry/descriptive-geometry/object|Folding card with parallel-line construction|projection,teaching
338|7|geometry/descriptive-geometry/object|Wooden box set of descriptive geometry models|set,teaching
301|7|geometry/descriptive-geometry/object|Row of wire solids on stands|wireframe,teaching
250|8.5|geometry/geodesic-architecture/photograph|Geodesic dome greenhouse reflected behind a formal pool|geodesic,architecture
253|8|geometry/geodesic-architecture/photograph|Close view of a geodesic lattice dome with monorail track|geodesic,architecture
257|8|geometry/geodesic-architecture/photograph|Illuminated geodesic sphere over water at dusk|geodesic,night,colour
262|7.5|geometry/geodesic-architecture/photograph|Geodesic dome beside a sweeping-roof pavilion at Expo 67|geodesic,architecture
"""
MODELS={"polyhedron-models":"Polyhedron model","surface-models":"Surface model","descriptive-geometry":"Descriptive geometry model"}
SRC={"si":("Smithsonian Open Access","CC0 1.0","https://creativecommons.org/publicdomain/zero/1.0/"),
     "met":("The Metropolitan Museum of Art Open Access","CC0 1.0","https://creativecommons.org/publicdomain/zero/1.0/"),
     "cma":("The Cleveland Museum of Art Open Access","CC0 1.0","https://creativecommons.org/publicdomain/zero/1.0/"),
     "wc":("Wellcome Collection","Public Domain Mark","https://creativecommons.org/publicdomain/mark/1.0/"),
     "loc":("Library of Congress Prints & Photographs","No known restrictions","https://www.loc.gov/rr/print/")}
def slug(s): return re.sub(r"[^A-Za-z0-9]+","_",s).strip("_")[:44].strip("_")
have={json.loads(l)["file"] for l in open(A+"/manifest.jsonl")}; n=0
with open(A+"/manifest.jsonl","a") as M, open(A+"/annotations.jsonl","a") as N:
    for line in PICKS.strip().splitlines():
        k,score,cls,feat,tags=line.split("|"); c=I[k]; dom,theme,form=cls.split("/")
        title=re.sub(r"\s+"," ",c["title"]).strip().strip("[]")
        rel=f"{dom}/{theme}/{c['src']}_{slug(str(c['id']))[-24:]}_{slug(title)}.jpg"
        if rel in have: continue
        os.makedirs(os.path.dirname(f"{A}/{rel}"),exist_ok=True); shutil.copyfile(f"{D}/{int(k):03d}.jpg",f"{A}/{rel}")
        data=open(f"{A}/{rel}","rb").read(); w,h=Image.open(f"{A}/{rel}").size; name,lic,lurl=SRC[c["src"]]
        if c["src"]=="wc" and c.get("lic")=="cc-0": lic="CC0 1.0"
        M.write(json.dumps({"file":rel,"group":dom,"subject":theme,"title":title,"source_page":c["page"],"source_file":c["img"],"license":lic,"license_url":lurl,
            "author":c.get("artist") or "Unidentified maker","credit":name,"description":title[:300],"orig_width":c["orig_width"],"orig_height":c["orig_height"],
            "width":w,"height":h,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"category":name,"source":name,"date_text":c.get("date",""),"object_id":str(c["id"])},ensure_ascii=False)+"\n")
        N.write(json.dumps({"file":rel,"score":float(score),"class":cls,"subject":title[:140],"features":feat,"tags":tags.split(",")+["relevance:core"]},ensure_ascii=False)+"\n")
        n+=1
print("added",n)
