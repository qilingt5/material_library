"""Infinite-flow story tags: a world (instance) and a role for every asset -> assets/story_tags.jsonl
Run after culture_tags.py and before build_catalog.py. Rules use domain, class form, tags and orientation."""
import json, re
A="/home/user/material_library/assets"
def load(n): return {r["file"]:r for r in map(json.loads,open(f"{A}/{n}"))}
man=load("manifest.jsonl"); ann=load("annotations.jsonl"); cul=load("culture_tags.jsonl")
GREEK_PEOPLE={"Pythagoras","Euclid","Archimedes","Homer","Hippocrates","Aristotle","Plato","Socrates","Sappho","Aeschylus","Sophocles","Euripides","Aristophanes","Herodotus","Thucydides","Hypatia","Ptolemy (astronomer)"}
FIELD_WORLD={"mathematicians":"mathematics-maze","scientists":"laboratory","writers":"library","musicians":"concert-hall"}
DOMAIN_WORLD={"greek":"greek-academy","legal":"courtroom","conflict":"battlefield","mathematics":"mathematics-maze","geometry":"mathematics-maze","ai":"laboratory","finance":"trading-floor","art":"painted-world","christmas":"winter-festival","sisyphus":"greek-academy","detective":"street-scene","perspectives":"library","myths":"greek-academy","china":"old-china","guoshi":"china-through-the-ages","plants":"wilderness","animals":"wilderness"}
SCENERY=re.compile(r"^(forest|woodland|swamp|park|avenue|mountain|sunset|mist|winter-forest|winter-trees|winter-landscape|panorama|tunnel|orchard|wetland-park|lone-tree|meadow-grass|reeds|pine-forest|architecture|birch|oak|pine|acacia|rain-tree|autumn|bare-tree|dead-tree|frost)$")
TEXT=re.compile(r"facsimile|broadside|document|title-page|title page|frontispiece|text-heavy|\bmap\b|tablet|magazine|cover")
PERSON=re.compile(r"\b(portrait|woman|man|girl|boy|child|lady|justice|moses|philosopher|warrior|soldier|officer|figure)\b")
def tags(f):
    a=ann[f]; parts=a["class"].split("/"); dom=parts[0]; cat=parts[1] if len(parts)>1 else ""; form=parts[-1]
    c=cul.get(f,{}); r=man[f]; T=" ".join([a["subject"]," ".join(a["tags"])]).lower().replace("no man's land","").replace("no man's-land","").replace("no-man's-land","")
    orient=c.get("orientation",""); login=c.get("login_screen_fit","none")
    if dom=="hiphop": return {"file":f,"story_world":"street-scene","story_role":"backdrop" if form in("mural-photograph","graffiti-photograph","scene-photograph") else "prop"}
    if dom in("ai","geometry"): return {"file":f,"story_world":DOMAIN_WORLD[dom],"story_role":"backdrop" if cat in("computer-rooms","geodesic-architecture") else "prop"}
    if dom=="christmas":
        role="backdrop" if cat in("winter-scenes","family-and-celebration") else ("character" if cat=="santa-and-folklore" or cat=="nativity-art" and f.rsplit("/",1)[-1] and "creche" in " ".join(a["tags"]) else "prop")
        return {"file":f,"story_world":DOMAIN_WORLD[dom],"story_role":role}
    if dom=="sisyphus": return {"file":f,"story_world":DOMAIN_WORLD[dom],"story_role":"character" if cat=="paintings" else "prop"}
    if dom=="guoshi": return {"file":f,"story_world":DOMAIN_WORLD[dom],"story_role":"character" if form.startswith("portrait") else "backdrop" if form in("painting","print","map") else "prop"}
    if dom=="china": return {"file":f,"story_world":DOMAIN_WORLD[dom],"story_role":"character" if form.startswith("portrait") or "carving" in form and cat=="farming" else "creature" if "dog" in a["tags"] and form=="tomb-model" else "backdrop" if form in("painting","photograph") or form in("print","textile") and orient=="landscape" and cat!="dress" else "prop"}
    if dom=="photo": return {"file":f,"story_world":"wilderness" if cat in("landscapes","skies-and-weather") else "modern-world","story_role":"prop" if cat in("objects","materials","food-and-drink") else "character" if "people" in a["tags"] and cat=="people-at-work" else "backdrop"}
    if dom=="myths": return {"file":f,"story_world":"courtroom" if cat=="orestes" else "battlefield" if cat=="trojan-horse" else DOMAIN_WORLD[dom],"story_role":"backdrop" if form=="painting" or "landscape" in a["tags"] else "character" if form=="sculpture" else "prop"}
    if dom=="perspectives": return {"file":f,"story_world":{"minds-and-measurement":"laboratory","markets-and-money":"trading-floor"}.get(cat,"library"),"story_role":"character" if form.startswith("portrait") else "backdrop" if form in("painting","photograph") and orient=="landscape" else "prop"}
    if dom=="detective": return {"file":f,"story_world":"street-scene" if cat in("london-streets","night-and-clues","detectives-and-rogues") else "concert-hall" if "theatre" in a["tags"] else "library","story_role":"character" if form.startswith("portrait") else "backdrop" if form in("painting","drawing") or "fog" in a["tags"] else "prop"}
    if dom=="finance":
        role="character" if form.startswith("portrait") else ("backdrop" if form in("interior-print","painting","print","photograph") and orient=="landscape" and cat in("markets-and-exchanges","banking-and-saving","trade-and-industry") else "prop")
        return {"file":f,"story_world":"trading-floor","story_role":role}
    if dom=="scenes": return {"file":f,"story_world":cat,"story_role":"backdrop"}
    if dom=="people":
        world="greek-academy" if r.get("person") in GREEK_PEOPLE else FIELD_WORLD.get(r.get("person_field",cat),"library")
    else: world=DOMAIN_WORLD.get(dom,"painted-world")
    if c.get("terrain_hazard"): role="hazard"
    elif dom=="animals": role="creature"
    elif form.startswith("portrait") and dom!="greek": role="character"
    elif dom=="people":
        role="backdrop" if re.match(r"(event-photograph|illustration-print|landscape-print|monument-print)$",form) else "prop"
    elif dom=="plants": role="backdrop" if SCENERY.match(form) else "prop"
    elif dom=="greek":
        if re.match(r"(site-|architecture$)",form): role="backdrop"
        elif form.startswith("portrait") or (login in("primary","candidate") and re.search(r"sculpture|figurine|terracotta|bronze",form)): role="character"
        elif re.match(r"(painting|print|photograph|lithograph)$",form): role="backdrop"
        else: role="prop"
    elif re.match(r"(object|medal|poster|ceramic|sculpture|still-life|flower-painting|study|animal-study)$",form): role="prop"
    elif dom=="art":
        if re.match(r"(print|drawing|painting|watercolor)$",form) and re.search(r"\b(carp|fish|goose|crow|cuckoo|dragon|birds?)\b",T) and not PERSON.search(T): role="prop"
        elif re.match(r"(print|drawing|painting|watercolor)$",form):
            role="backdrop" if orient=="landscape" else ("character" if PERSON.search(T) else "prop")
        else: role="backdrop"
    else:  # legal, conflict, mathematics pictures
        if TEXT.search(T): role="prop"
        elif orient=="portrait" and PERSON.search(T): role="character"
        else: role="backdrop"
    return {"file":f,"story_world":world,"story_role":role}
if __name__=="__main__":
    out=[tags(f) for f in man if f in ann]
    open(A+"/story_tags.jsonl","w").writelines(json.dumps(o)+"\n" for o in out)
    import collections
    print(len(out)); print(collections.Counter(o["story_role"] for o in out))
    for w,n in collections.Counter(o["story_world"] for o in out).most_common():
        print(w,n,dict(collections.Counter(o["story_role"] for o in out if o["story_world"]==w)))
