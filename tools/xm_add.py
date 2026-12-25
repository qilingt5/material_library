"""Add the reviewed Christmas artworks to assets/christmas/. usage: xm_add.py stagedir"""
import json, sys, os, re, hashlib, shutil
from PIL import Image
A="/home/user/material_library/assets"; D=sys.argv[1]; I=json.load(open(D+"/index.json"))
# stage number | score | theme/form | features | tags
PICKS="""
0|9|nativity-art/painting|Gold-toned panel of the three kings offering gifts to the Child under a timber stable|magi,gold,renaissance
2|9|nativity-art/painting|Shepherds and Mary bending over the infant inside a ruined stable|shepherds,renaissance
4|8.5|nativity-art/manuscript|Book of Hours page with a Nativity miniature inside a bright floral border|manuscript,floral-border
16|8|nativity-art/creche-figure|Costumed crib figure of an attendant of the Magi on a grey ground|creche,figure,cutout-friendly
18|8.5|nativity-art/creche-figure|Costumed crib figure of the young king in a blue cloak and turban|creche,figure,cutout-friendly
24|8.5|nativity-art/manuscript|Illuminated Nativity leaf with a painted border of flowers and insects|manuscript,floral-border
25|8.5|nativity-art/manuscript|Gothic psalter leaf of the Nativity in blue and gold|manuscript,gold
32|8|nativity-art/print|Woodcut Nativity under an open timber roof with angels|woodcut,monochrome
33|8.5|nativity-art/manuscript|Psalter miniature of the Nativity on a gold and orange ground|manuscript,gold,landscape
52|8|nativity-art/print|Finely engraved Nativity beneath Gothic arches|engraving,monochrome
140|9|nativity-art/sculpture|Painted and gilded relief of the Adoration of the Magi|relief,gold,magi
171|9|santa-and-folklore/stained-glass|Stained-glass window of Saint Nicholas in bishop's vestments, jewel colours|saint-nicholas,stained-glass,vivid-colour
192|9|nativity-art/painting|Gold-ground panel of the Magi with a hill town behind|magi,gold,medieval
193|9|nativity-art/painting|Richly coloured Adoration of the Magi before classical arches|magi,vivid-colour
194|9|nativity-art/painting|Mary, Joseph and shepherds kneeling around the child in an open landscape|shepherds,renaissance,landscape
196|8|nativity-art/painting|Long predella panel of the Nativity in a rocky landscape|panorama,renaissance
217|8.5|nativity-art/painting|Close half-length view of a king presenting a gift to the Child|magi,oil
219|8.5|nativity-art/enamel|Glossy enamel plaque of the Adoration in deep blue and ochre|enamel,vivid-colour
249|9|nativity-art/painting|Warmly lit Nativity with cherubs around the sleeping infant|warm-light,oil
278|8.5|nativity-art/painting|The three kings against a deep blue sky, flat decorative style|magi,decorative,landscape
266|9|santa-and-folklore/painting|Saint Nicholas with his sack pausing by a fireplace at night, 1830s oil|santa,fireplace,oil
258|8.5|santa-and-folklore/print|Printed cloth with a round, bearded Santa holding toys, framed by small scenes|santa,textile,vintage
172|8|santa-and-folklore/print|Two-part magazine engraving of Santa's presents, night above and street below|santa,engraving,monochrome
175|7.5|santa-and-folklore/print|Engraving of Santa handing out gifts in an army camp|santa,engraving,civil-war
289|7.5|santa-and-folklore/card|Red-suited Santa carrying a Votes for Women banner on a holiday postcard|santa,postcard,suffrage
311|7.5|santa-and-folklore/card|Devotional card of Saint Nicholas with mitre and crozier in a lace-like frame|saint-nicholas,holy-card
150|9|cards-and-posters/card|Victorian card of a child and a robin hauling holly on a cart in snow|victorian,robin,holly
152|8.5|cards-and-posters/card|Prize-winning 1881 card with an allegorical figure and fringed silk border|prize-card,fringe
162|9|cards-and-posters/card|Vienna Workshop card with a hedgehog and small tree in blue snowfall|art-nouveau,hedgehog,flat-colour
158|9|cards-and-posters/poster|1898 magazine poster of the Magi under a radiating star in green and cream|poster,star,art-nouveau
190|9|cards-and-posters/poster|Poster of a child in a red hood reading in a winter wood|poster,red,flat-colour
215|9|cards-and-posters/card|Chromolithograph greeting with a horse-drawn sleigh inside a fir border|sleigh,greeting,vivid-colour
230|8.5|cards-and-posters/card|Victorian card of child cooks in a kitchen|victorian,humour
231|8.5|cards-and-posters/card|Fairy figure with tiny dancers on a snowy greeting card|victorian,fairy
233|7|cards-and-posters/card|Hand-lettered 1939 greeting with dancers under holly|greeting,hand-drawn
251|9|cards-and-posters/poster|Modern 1921 greeting with an orange striped cat on a flat ochre ground|cat,flat-colour,modernist
303|7.5|cards-and-posters/card|Chromolithograph of a girl in a red shawl walking through snow|chromolithograph,snow
322|8|cards-and-posters/poster|Bright yellow and red handbill for a Christmas pantomime|theatre,handbill,vivid-colour
77|7|cards-and-posters/poster|1930s poster for a marionette performance of A Christmas Carol|theatre,wpa,dickens
88|7.5|cards-and-posters/poster|Poster of children with a lighting outfit for Christmas trees|advertisement,lights,vintage
148|9.5|winter-scenes/print|Crowded skating pond with a bridge, hand-coloured lithograph|skating,crowd,landscape
181|9|winter-scenes/print|Lively hand-coloured view of skaters in Central Park|skating,crowd,landscape
183|9|winter-scenes/painting|Skaters on a river under a wide winter sky with russet trees|skating,oil,landscape
177|9|winter-scenes/painting|Dutch village church and skaters under a heavy grey sky|skating,village,landscape
195|9|winter-scenes/print|Snowbound farmhouse and yard, hand-coloured|farm,snow,landscape
204|8|winter-scenes/print|Small snowy farm with haystack on a cream sheet|farm,snow,landscape
211|9|winter-scenes/print|Sleighs passing a large country house in snow|sleigh,snow,landscape
223|8.5|winter-scenes/print|Glossy print of sleigh and skaters with a child on the steps|sleigh,skating,vivid-colour
203|9|winter-scenes/painting|Dutch winter landscape with figures on a frozen stream|landscape,oil
206|8|winter-scenes/painting|Two figures on a quiet snow-covered avenue|snow,quiet,landscape
207|8.5|winter-scenes/painting|Snowy town street in low evening sun|town,snow,landscape
160|7.5|winter-scenes/painting|Red-clad figure in a snowy yard, loose brushwork|snow,red,oil
159|8|winter-scenes/print|Lithograph of a lamp-lit street piled with snow|town,night,monochrome
169|7.5|winter-scenes/painting|Riders and children on a snowy road, watercolour|horses,watercolour,landscape
176|8.5|winter-scenes/print|Japanese woodblock of a snow-covered seaside village|japan,woodblock,landscape
286|8.5|winter-scenes/painting|Horse sleigh racing across snow, shown in its gilt frame|sleigh,framed,crop-needed
285|7.5|winter-scenes/print|Dark mezzotint of a sleigh passing a village church|sleigh,monochrome
226|8|winter-scenes/print|Engraving of young people packed into a speeding sleigh|sleigh,engraving,monochrome
155|9|family-and-celebration/painting|Family gathered in a panelled room as a visitor arrives, warm oil|family,interior,warm-light
170|8.5|family-and-celebration/painting|Farmers preparing turkeys beside a snowy yard|farm,food,oil
236|9|family-and-celebration/print|Two children carrying home a fir tree through snow|children,tree,vivid-colour
276|9|family-and-celebration/print|Children carrying a tree and greenery, hand-coloured lithograph|children,tree,vintage
277|8|family-and-celebration/print|Engraving of a household dancing around a decorated tree|tree,family,monochrome
234|8|family-and-celebration/painting|A woman kneeling with a child by a window at dawn|morning,warm-light
10|8|family-and-celebration/print|Engraving of people cutting evergreens in the woods|evergreens,engraving,monochrome
9|7.5|family-and-celebration/print|Engraving of a winter street with wreaths and passers-by|street,engraving,monochrome
295|8|family-and-celebration/print|Coloured drawing of a family at the Christmas table|meal,family
297|7.5|family-and-celebration/print|Busy street market in snow with trees and livestock|market,crowd,monochrome
298|7.5|family-and-celebration/print|A cook lifting a plum pudding from the pot|food,pudding,monochrome
315|8|family-and-celebration/print|Hospital ward party around a tall decorated tree|hospital,tree,community
139|7|family-and-celebration/photograph|Children gazing at a department-store Christmas window, about 1910|shop-window,children,photograph
255|7.5|ornaments-and-objects/ornament|Pink lantern-shaped tree ornament on a plain ground|ornament,cutout-friendly
256|8|ornaments-and-objects/ornament|Iced and painted diamond-shaped biscuit ornament|gingerbread,cutout-friendly
253|7|ornaments-and-objects/ornament|Baked dough dog ornament on a plain ground|dough,cutout-friendly
247|6.5|ornaments-and-objects/ornament|Mid-century glass ornament photographed with a colour bar|glass,crop-needed
264|8|ornaments-and-objects/sleigh|Carved and painted sleigh with swan-neck runners|sleigh,object,cutout-friendly
185|8|ornaments-and-objects/sleigh|Coachbuilder's colour drawing of a red-runnered sleigh|sleigh,design-drawing
186|7.5|ornaments-and-objects/sleigh|Line-and-wash design for a blue sleigh|sleigh,design-drawing
308|8.5|botanicals/botanical-plate|Botanical study of a mistletoe stem with white berries|mistletoe,botanical
293|8|botanicals/botanical-plate|Engraved Christmas rose with leaves and flowers|hellebore,engraving
292|7.5|botanicals/botanical-plate|Engraved study plate led by the Christmas rose|hellebore,engraving
"""
SRC={"si":("Smithsonian Open Access","CC0 1.0","https://creativecommons.org/publicdomain/zero/1.0/"),
     "met":("The Metropolitan Museum of Art Open Access","CC0 1.0","https://creativecommons.org/publicdomain/zero/1.0/"),
     "cma":("The Cleveland Museum of Art Open Access","CC0 1.0","https://creativecommons.org/publicdomain/zero/1.0/"),
     "wc":("Wellcome Collection","Public Domain Mark","https://creativecommons.org/publicdomain/mark/1.0/"),
     "loc":("Library of Congress Prints & Photographs","No known restrictions","https://www.loc.gov/rr/print/")}
def slug(s): return re.sub(r"[^A-Za-z0-9]+","_",s).strip("_")[:44].strip("_")
have={json.loads(l)["file"] for l in open(A+"/manifest.jsonl")}; n=0
with open(A+"/manifest.jsonl","a") as M, open(A+"/annotations.jsonl","a") as N:
    for line in PICKS.strip().splitlines():
        k,score,cls,feat,tags=line.split("|"); c=I[k]; theme,form=cls.split("/"); dom="christmas"
        title=re.sub(r"\s+"," ",c["title"]).strip().strip("[]")
        rel=f"christmas/{theme}/{c['src']}_{slug(str(c['id']))[-24:]}_{slug(title)}.jpg"
        if rel in have: continue
        os.makedirs(os.path.dirname(f"{A}/{rel}"),exist_ok=True); shutil.copyfile(f"{D}/{int(k):03d}.jpg",f"{A}/{rel}")
        data=open(f"{A}/{rel}","rb").read(); w,h=Image.open(f"{A}/{rel}").size; name,lic,lurl=SRC[c["src"]]
        if c["src"]=="wc" and c.get("lic")=="cc-0": lic="CC0 1.0"
        M.write(json.dumps({"file":rel,"group":dom,"subject":theme,"title":title,"source_page":c["page"],"source_file":c["img"],"license":lic,"license_url":lurl,
            "author":c.get("artist") or "Unidentified maker","credit":name,"description":title[:300],"orig_width":c["orig_width"],"orig_height":c["orig_height"],
            "width":w,"height":h,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"category":name,"source":name,"date_text":c.get("date",""),"object_id":str(c["id"])},ensure_ascii=False)+"\n")
        N.write(json.dumps({"file":rel,"score":float(score),"class":"christmas/"+cls,"subject":title[:140],"features":feat,"tags":tags.split(",")+["relevance:core"]},ensure_ascii=False)+"\n")
        n+=1
print("added",n)
