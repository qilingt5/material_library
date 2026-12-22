"""Modern-look series of classical Greek login and title artwork -> assets/greek_modern/.
usage: greek_series.py isnet.onnx fontcache"""
import sys, os, re, json, csv, math, collections, requests, numpy as np, onnxruntime as ort
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
MODEL,FC=sys.argv[1:3]; ROOT="/home/user/material_library"; A=ROOT+"/assets/"; OUT=A+"greek_modern"; os.makedirs(FC,exist_ok=True)
def font(kind,size):
    p=f"{FC}/{kind}.ttf"
    if not os.path.exists(p):
        css=requests.get("https://fonts.googleapis.com/css2?family="+{"card":"Inter:wght@800","impact":"Anton"}[kind],timeout=60).text
        open(p,"wb").write(requests.get(re.search(r"url\((https://[^)]+\.ttf)\)",css).group(1),timeout=60).content)
    return ImageFont.truetype(p,size)
MAN={json.loads(l)["file"]:json.loads(l) for l in open(A+"manifest.jsonl")}
# ---- sources (paths under assets/) ----
F={ "epik": "greek/08_roman_greece/sculpture/met_248475_Marble_head_of_Epikouros.jpg", "herm": "greek/06_classical/sculpture/met_255420_Marble_head_of_a_bearded_man_from_a_herm.jpg", "gem": "greek/06_classical/portraits_thinkers/met_244952_Carnelian_engraved_gem_with_a_portrait_of_Sokrates.jpg", "david": "greek/09_reception/paintings/met_436105_The_Death_of_Socrates.jpg", "remb": "greek/09_reception/paintings/met_437394_Aristotle_with_a_Bust_of_Homer.jpg", "plato": "greek/09_reception/prints_drawings/met_387849_The_bust_of_Plato_in_a_niche.jpg", "symp": "greek/09_reception/prints_drawings/met_399895_Plato_s_symposium_Socrates_and_his_companions_seated_around_a_table_di.jpg", "arist": "people/scientists/aristotle/wellcome_V0000202_aristotle.jpg", "sphinx": "greek/05_archaic/sculpture/cma_110236_Marble_head_of_a_sphinx.jpg", "kore": "greek/06_classical/sculpture/cma_106469_Head_of_a_kore_Amorgos.jpg", "woman": "greek/07_hellenistic/sculpture/cma_117815_Head_of_a_woman.jpg", "alex": "greek/07_hellenistic/sculpture/cma_109043_Head_of_Alexander_the_Great.jpg", "youth": "greek/06_classical/sculpture/cma_109561_Head_of_a_youth_Severe_style.jpg", "aphro": "greek/08_roman_greece/sculpture/cma_108854_Head_of_Aphrodite.jpg", "herak": "greek/07_hellenistic/bronze/cma_146178_Head_of_Herakles_refashioned_as_a_weight.jpg", "apollo": "greek/08_roman_greece/sculpture/cma_540827_Head_of_Apollo.jpg", "mirror": "greek/07_hellenistic/bronze/cma_147042_Box_mirror_lid_with_the_head_of_Athena.jpg", "owl": "greek/06_classical/coins/cma_101482_Athenian_tetradrachm_Athena_and_owl.jpg", "portico": "greek/09_reception/photograph/cma_157135_Western_portico_of_the_Parthenon.jpg", "parth": "greek/09_reception/photograph/cma_164755_The_Parthenon.jpg", "acro": "greek/09_reception/photograph/cma_439484_View_of_the_Acropolis.jpg", "soc_o": "greek/09_reception/prints_drawings/wc_wwr33xdq_Socrates_outline_bust.jpg", "soc_r": "greek/09_reception/prints_drawings/wc_grhdbdvm_Socrates_bust_after_Rubens.jpg", "soc_p": "greek/09_reception/prints_drawings/wc_tvce7yjd_Socrates_in_profile_after_Raphael.jpg", "garden": "greek/09_reception/prints_drawings/wc_cftvurbw_Plato_discussing_philosophy_in_the_garden_of_the.jpg", "sounion": "greek/09_reception/prints_drawings/wc_kj9t256w_Plato_and_his_disciples_at_Cape_Sounion.jpg", "athens": "greek/09_reception/prints_drawings/wc_ap97ub7z_The_School_of_Athens.jpg", "twenty": "greek/09_reception/prints_drawings/wc_nc3yfrtm_Twenty_portraits_of_ancient_thinkers.jpg", "ar_t": "greek/09_reception/prints_drawings/wc_uqcwrgu6_Aristotle.jpg", "ar_p": "greek/09_reception/prints_drawings/wc_p6wzvgfh_Aristotle_in_profile_after_Rubens.jpg", "ar_f": "greek/09_reception/prints_drawings/wc_bdze7h8v_Aristotle_after_Raphael.jpg", "archi": "greek/09_reception/prints_drawings/wc_h26kg8t7_Archimedes_after_Raphael.jpg", "diog": "greek/09_reception/prints_drawings/wc_stku9ep7_Diogenes_after_Raphael.jpg", "py_f": "greek/09_reception/prints_drawings/wc_q4f8vd2p_Pythagoras_after_Raphael.jpg", "py_b": "greek/09_reception/prints_drawings/wc_jsgfwpus_Pythagoras_bust.jpg", "py_c": "greek/09_reception/prints_drawings/wc_s2ws3e6e_Pythagoras_after_Raphael.jpg"}
assert all(p in MAN for p in F.values())
# ---- helpers ----
SES=ort.InferenceSession(MODEL,providers=["CPUExecutionProvider"]); CUT={}
def cut(key):
    if key not in CUT:
        im=Image.open(A+F[key]).convert("RGB")
        x=np.asarray(im.resize((1024,1024)),np.float32)/255-0.5
        y=SES.run(None,{SES.get_inputs()[0].name:x.transpose(2,0,1)[None]})[0][0,0]
        y=np.clip(((y-y.min())/(np.ptp(y)+1e-8)-0.08)/0.84,0,1)
        c=im.convert("RGBA"); c.putalpha(Image.fromarray((y*255).astype(np.uint8)).resize(im.size,Image.BILINEAR))
        CUT[key]=c.crop(c.getchannel("A").point(lambda v:255 if v>60 else 0).getbbox())
    return CUT[key]
def pic(key,w,h,cy=0.35,trim=0.05):
    im=Image.open(A+F[key]).convert("RGB"); tx,ty=int(im.width*trim),int(im.height*trim)
    return ImageOps.fit(im.crop((tx,ty,im.width-tx,im.height-ty)),(w,h),Image.LANCZOS,centering=(0.5,cy))
def grad(w,h,a,b):
    t=(np.linspace(0,1,w)[None,:]*0.7+np.linspace(0,1,h)[:,None]*0.3)[...,None]
    return Image.fromarray((np.array(a)*(1-t)+np.array(b)*t).astype(np.uint8)).convert("RGBA")
def flat(w,h,c): return Image.new("RGBA",(w,h),c+(255,))
def duo(im,a,b):
    g=np.asarray(ImageOps.autocontrast(im.convert("L"),1),np.float32)[...,None]/255
    return Image.fromarray((np.array(a)*(1-g)+np.array(b)*g).astype(np.uint8)).convert("RGBA")
def halftone(im,ink,paper,step=7):
    g=ImageOps.autocontrast(im.convert("L"),2); sm=g.resize((g.width//step,g.height//step),Image.BOX)
    out=Image.new("RGB",(g.width*2,g.height*2),paper); d=ImageDraw.Draw(out)
    for j in range(sm.height):
        for i in range(sm.width):
            r=(1-sm.getpixel((i,j))/255)**0.85*step*1.36
            cx,cy=(i+0.5)*step*2,(j+0.5)*step*2
            if r>0.6: d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=ink)
    return out.resize(g.size,Image.LANCZOS).convert("RGBA")
def fade_left(im,width):
    a=np.full((im.height,im.width),255,np.float32); a[:,:width]=np.linspace(0,255,width)[None,:]
    im=im.convert("RGBA"); im.putalpha(Image.fromarray(a.astype(np.uint8))); return im
def fit(c,mw,mh):
    k=min(mw/c.width,mh/c.height); return c.resize((max(1,int(c.width*k)),max(1,int(c.height*k))),Image.LANCZOS)
def shadow(c,blur=28,alpha=0.45):
    pad=blur*3; s=Image.new("RGBA",(c.width+pad*2,c.height+pad*2),(0,0,0,0))
    s.paste((0,0,0,int(255*alpha)),(pad,pad),c.getchannel("A")); return s.filter(ImageFilter.GaussianBlur(blur)),pad
def put_cut(im,key,cx,by,mw,mh,lift=0):
    if key in ("gem","mirror","owl"):  # round objects float in the middle of the shape behind them
        c=fit(cut(key),int(mw*0.92),int(mh*0.66)); by=(540 if im.width>im.height else 720)+c.height//2
    else: c=fit(cut(key),mw,mh)
    x,y=int(cx-c.width/2),int(by-c.height-lift); s,pad=shadow(c)
    im.alpha_composite(s,(x-pad+24,y-pad+30)) if x-pad+24>=0 and y-pad+30>=0 else None
    im.alpha_composite(c,(x,max(0,y)))
# ---- styles: each returns (image, title colour, subtitle colour). wide=True: art on the right; else art on top ----
INK=(16,16,20); PAPER=(243,236,222); LIME=(200,243,29); CORAL=(232,90,54); NAVY=(24,30,66); GOLD=(214,176,92); SKY=(130,205,255); ROSE=(255,150,120)
def geo(wide): return (1920,1080,1380,540) if wide else (1080,1920,540,720)
def spotlight(key,wide,v,dy=0,ds=1.0):
    bg,disc,title=[((24,16,56),(70,36,140),0),((6,38,48),(14,96,108),1),((40,12,30),(128,28,72),2)][v%3]
    W,H,cx,cy=geo(wide); im=grad(W,H,bg,disc); d=ImageDraw.Draw(im); acc=[LIME,(255,214,10),ROSE][v%3]; r=int((390 if wide else 430)*ds)
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=acc+(255,))
    put_cut(im,key,cx,H+10 if wide else 1340,820 if wide else 900,940 if wide else 1050,-dy)
    return im,(255,255,255),acc
def sundisc(key,wide,v,dy=0,ds=1.0):
    acc,ink=[(CORAL,NAVY),((36,118,110),(20,40,44)),((186,62,96),(52,20,40))][v%3]
    W,H,cx,cy=geo(wide); im=flat(W,H,PAPER); d=ImageDraw.Draw(im); r=int((430 if wide else 450)*ds)
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=acc+(255,))
    for k in range(10): d.rectangle([cx-r,cy+60+k*40,cx+r,cy+60+k*40+4+k*2],fill=PAPER+(255,))
    put_cut(im,key,cx,H+10 if wide else 1330,780 if wide else 880,920 if wide else 1020,-dy)
    return im,ink,acc
def arch(key,wide,v,dy=0,ds=1.0):
    wall,hole=[((222,214,200),(52,82,120)),((214,224,216),(150,72,52)),((226,216,224),(46,62,56))][v%3]
    W,H,cx,cy=geo(wide); im=flat(W,H,wall); d=ImageDraw.Draw(im); hw=int(360*ds); top=110 if wide else 200; base=H-90 if wide else 1260
    d.ellipse([cx-hw,top,cx+hw,top+2*hw],fill=hole+(255,)); d.rectangle([cx-hw,top+hw,cx+hw,base],fill=hole+(255,))
    d.rectangle([cx-hw-70,base,cx+hw+70,base+26],fill=tuple(int(c*0.8) for c in wall)+(255,))
    put_cut(im,key,cx,base,600 if wide else 720,790 if wide else 940,-dy)
    return im,(28,30,38),hole
def blocks(key,wide,v,dy=0,ds=1.0):
    a,b,c=[((16,16,20),LIME,(122,60,240)),((243,236,222),(18,120,200),CORAL),((30,24,60),ROSE,(18,200,200))][v%3]
    W,H,cx,cy=geo(wide); im=flat(W,H,a); d=ImageDraw.Draw(im)
    if wide: d.rectangle([1080,0,1680,1080],fill=b+(255,)); d.rectangle([1680,620,1920,1080],fill=c+(255,)); d.ellipse([940,90,1220,370],fill=c+(255,))
    else: d.rectangle([150,0,930,1330],fill=b+(255,)); d.rectangle([760,1330,1080,1520],fill=c+(255,)); d.ellipse([40,180,340,480],fill=c+(255,))
    put_cut(im,key,cx,H+10 if wide else 1330,760 if wide else 900,900 if wide else 1100,-dy)
    title=(20,20,26) if a[0]>200 else (255,255,255)
    return im,title,(b if a[0]<60 else c)
def panel(wide): return (1080,0,840,1080) if wide else (0,0,1080,1250)
def halftone_s(key,wide,v,**k):
    paper,ink=[(LIME,INK),(CORAL,(40,8,20)),(SKY,(8,24,60)),(PAPER,NAVY)][v%4]
    W,H=geo(wide)[:2]; x,y,w,h=panel(wide); im=flat(W,H,paper); t=halftone(pic(key,w,h,0.3),ink,paper)
    if wide: t=fade_left(t,120)
    im.alpha_composite(t,(x,y)); return im,ink,ink
def blueprint(key,wide,v,**k):
    base,light,line=[((10,44,110),(228,242,255),SKY),((16,52,44),(226,248,232),(140,230,180)),((60,20,48),(255,232,240),(255,170,200))][v%3]
    W,H=geo(wide)[:2]; x,y,w,h=panel(wide); im=flat(W,H,base); d=ImageDraw.Draw(im); grid=tuple(min(255,c+32) for c in base)
    for gx in range(0,W,60): d.line([(gx,0),(gx,H)],fill=grid,width=2)
    for gy in range(0,H,60): d.line([(0,gy),(W,gy)],fill=grid,width=2)
    t=duo(pic(key,w,h,0.3,0.08),base,light)
    if wide: t=fade_left(t,160)
    im.alpha_composite(t,(x,y)); d=ImageDraw.Draw(im); cx,cy=x+w//2,y+int(h*0.4)
    for r in (300,400): d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=line+(255,),width=3)
    d.line([(cx-460,cy),(cx+460,cy)],fill=line+(150,),width=2); d.line([(cx,cy-460),(cx,cy+460)],fill=line+(150,),width=2)
    return im,(255,255,255),line
def goldframe(key,wide,v,**k):
    line=[GOLD,(196,206,220),(205,130,90)][v%3]
    W,H=geo(wide)[:2]; x,y,w,h=panel(wide); im=flat(W,H,(12,12,14))
    t=pic(key,w,h,0.25).convert("RGBA")
    if wide: t=fade_left(t,260)
    im.alpha_composite(t,(x,y)); d=ImageDraw.Draw(im)
    box=[1010,110,1800,970] if wide else [90,110,990,1180]; d.rectangle(box,outline=line+(255,),width=3); d.rectangle([v+16 for v in box],outline=line+(120,),width=1)
    return im,line,(235,230,220)
def duotone(key,wide,v,**k):
    a,b=[((14,22,58),(255,160,128)),((10,44,40),(240,226,170)),((44,14,60),(255,190,210)),((20,20,26),(200,243,29))][v%4]
    W,H=geo(wide)[:2]; im=duo(pic(key,W,H if wide else 1300,0.4,0.03),a,b)
    if not wide: full=flat(W,H,a); full.alpha_composite(im,(0,0)); im=full
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(sh)
    d.rectangle([-200,0,800,H+200] if wide else [-200,1100,W+200,H+200],fill=a+(225,)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(110 if wide else 70)))
    return im,(255,240,232),b
STYLE=dict(spotlight=spotlight,sundisc=sundisc,arch=arch,blocks=blocks,halftone=halftone_s,blueprint=blueprint,goldframe=goldframe,duotone=duotone)
CUTSTYLES={"spotlight","sundisc","arch","blocks"}
def label(im,title,sub,tc,sc,wide):
    d=ImageDraw.Draw(im); W,H=im.size; size=200 if wide else 190; maxw=800 if wide else 940
    while d.textlength(title,font=font("impact",size))>maxw: size-=6
    x=110 if wide else 70; y=H-230 if wide else H-330
    d.text((x,y),title,font=font("impact",size),fill=tc,anchor="ls")
    fs=34
    while d.textlength(sub,font=font("card",fs))>maxw: fs-=1
    d.text((x,y+78),sub,font=font("card",fs),fill=sc,anchor="ls"); return im
# ---- designs: id, source, style, variant, title, factual subtitle, culture values ----
W_="wisdom-and-learning"; DI="dialogue-and-collaboration"; IN="integrity-and-ethics"; LE="leadership-and-vision"; CU="innovation-and-curiosity"
ST="trust-and-stability"; EX="excellence-and-achievement"; CR="craftsmanship-and-quality"; HE="heritage-and-tradition"; TR="trade-and-value"
GR="growth-and-renewal"; AR="creativity-and-arts"; LG="heritage-and-tradition"; TM="teamwork-and-community"; OR="heritage-and-tradition"
D=[
("socrates_david","david","duotone",0,"SOCRATES","Jacques-Louis David, The Death of Socrates, 1787",[IN,W_]),
("socrates_rubens","soc_r","halftone",1,"SOCRATES","Engraving by P. Pontius after Rubens, 1638",[IN,W_]),
("socrates_profile","soc_p","blueprint",0,"SOCRATES","Engraving by D. Cunego after Raphael, 1783",[W_,CU]),
("socrates_outline","soc_o","halftone",0,"ASK WHY","Socrates, line engraving",[CU,W_]),
("socrates_gem","gem","spotlight",0,"SOCRATES","Carnelian gem, Roman, 1st century BCE to 1st century CE",[IN,HE]),
("plato_bust","plato","halftone",0,"PLATO","Etching and engraving, about 1620",[W_,DI]),
("plato_sounion","sounion","duotone",1,"PLATO","Plato and his disciples at Sounion, engraving, 1817",[W_,TM]),
("plato_garden","garden","duotone",2,"DIALOGUE","Plato in the garden of the Academy, etching",[DI,W_]),
("symposium","symp","duotone",0,"DIALOGUE","Plato's Symposium, etching",[DI,TM]),
("school_of_athens","athens","duotone",1,"THE ACADEMY","The School of Athens, engraving after Raphael",[W_,DI]),
("aristotle_rembrandt","remb","goldframe",0,"ARISTOTLE","Rembrandt, Aristotle with a Bust of Homer, 1653",[W_,LG]),
("aristotle_engraved","arist","blueprint",0,"LOGIC","Aristotle, line engraving by S. Jesi",[W_,CU]),
("aristotle_raphael","ar_f","halftone",2,"ARISTOTLE","Etching by P. Fidanza after Raphael",[W_,CU]),
("aristotle_stipple","ar_t","blueprint",1,"REASON","Aristotle, stipple engraving by A. Tardieu",[W_,IN]),
("aristotle_profile","ar_p","goldframe",2,"ARISTOTLE","Line engraving after Rubens",[W_,HE]),
("pythagoras_cunego","py_c","blueprint",2,"PYTHAGORAS","Engraving by D. Cunego after Raphael, 1782",[CU,W_]),
("pythagoras_fidanza","py_f","halftone",3,"FOCUS","Pythagoras, etching after Raphael",[EX,W_]),
("pythagoras_bust","py_b","blueprint",0,"PROOF","Pythagoras, line engraving by B. Bartoccini",[CU,ST]),
("archimedes","archi","blueprint",1,"ARCHIMEDES","Line engraving after Raphael",[CU,EX]),
("diogenes","diog","halftone",1,"DIOGENES","Line engraving after Raphael",[IN,CU]),
("thinkers","twenty","halftone",3,"THINKERS","Twenty ancient philosophers, engraving by J.W. Cook",[W_,LG]),
("parthenon_portico","portico","duotone",0,"FOUNDATIONS","Western portico of the Parthenon, photograph, 1882",[OR,ST]),
("parthenon","parth","duotone",1,"ENDURING","The Parthenon, photograph, 1852",[ST,LG]),
("acropolis","acro","duotone",3,"THE LONG VIEW","The Acropolis, photograph, about 1880",[LE,OR]),
("epicurus","epik","spotlight",0,"EPICURUS","Roman copy of a Greek portrait, 2nd century CE",[W_,GR]),
("epicurus_arch","epik","arch",0,"WELL-BEING","Epicurus, Roman copy of a Greek portrait",[GR,TM]),
("athens_herm","herm","sundisc",0,"ATHENS","Marble head from a herm, Attic, 450-425 BCE",[HE,OR]),
("alexander","alex","sundisc",1,"ALEXANDER","Marble head, Hellenistic, about 300-200 BCE",[LE,EX]),
("alexander_blocks","alex","blocks",0,"LEAD","Head of Alexander the Great, about 300-200 BCE",[LE,EX]),
("sphinx","sphinx","spotlight",2,"CURIOSITY","Marble head of a sphinx, about 540-520 BCE",[CU,HE]),
("kore","kore","arch",1,"PRESENCE","Head of a kore, about 480-460 BCE",[HE,ST]),
("woman_calm","woman","arch",2,"CLARITY","Marble head of a woman, Greek, 400-200 BCE",[IN,ST]),
("woman_blocks","woman","blocks",1,"BALANCE","Marble head of a woman, Greek, 400-200 BCE",[ST,GR]),
("youth","youth","blocks",2,"BEGIN","Head of a youth, about 470 BCE",[GR,OR]),
("aphrodite","aphro","sundisc",2,"HARMONY","Head of Aphrodite, Roman, about 100-200 CE",[AR,TM]),
("aphrodite_arch","aphro","arch",0,"GRACE","Head of Aphrodite, Roman, about 100-200 CE",[AR,CR]),
("apollo","apollo","spotlight",1,"APOLLO","Marble head, Roman Imperial",[AR,EX]),
("herakles","herak","spotlight",2,"STRENGTH","Bronze head of Herakles, about 300-200 BCE",["resilience-and-endurance",EX]),
("athena_mirror","mirror","spotlight",1,"ATHENA","Box mirror lid, about 330-270 BCE",[W_,LE]),
("owl_coin","owl","sundisc",0,"VALUE","Athenian tetradrachm with Athena and owl, 5th century BCE",[TR,CR]),
("owl_blocks","owl","blocks",0,"INSIGHT","Athenian silver coin, 5th century BCE",[W_,TR]),
("sphinx_blocks","sphinx","blocks",1,"QUESTION","Marble head of a sphinx, about 540-520 BCE",[CU,DI]),
]
MOBILE={"socrates_david","socrates_rubens","plato_bust","plato_sounion","aristotle_rembrandt","aristotle_engraved","school_of_athens","epicurus","athens_herm","alexander",
 "woman_calm","aphrodite_arch","sphinx","apollo","athena_mirror","pythagoras_cunego","parthenon_portico","youth"}
index=[]
def record(path,form,did,key,style,values,title="",sub="",note=""):
    m=MAN[F[key]]; im=Image.open(path)
    values=list(dict.fromkeys(values))
    index.append(dict(file=os.path.relpath(path,OUT),form=form,design=did,style=style,title=title,caption=sub,culture_values=values,
        width=im.width,height=im.height,animated=getattr(im,"n_frames",1)>1,login_use={"desktop":"art right, form left","desktop-clean":"art right, form left; no text",
        "mobile":"art top, form bottom","layer":"parallax layer","loop":"looping background, form left"}[form],
        source_file=F[key],source_license=m["license"],source_page=m["source_page"],source_credit=m.get("source",""),note=note))
def out(form,name):
    os.makedirs(f"{OUT}/{form}",exist_ok=True); return f"{OUT}/{form}/{name}"
for did,key,style,v,title,sub,values in D:
    note="source frame or margin may show at the edge" if style=="goldframe" else ""
    for wide,form in ((True,"desktop"),(False,"mobile")):
        if not wide and did not in MOBILE: continue
        im,tc,sc=STYLE[style](key,wide,v)
        if wide:
            p=out("desktop-clean",did+".jpg"); im.convert("RGB").save(p,quality=85,optimize=True); record(p,"desktop-clean",did,key,style,values,note=note)
        p=out(form,did+".jpg"); label(im.copy(),title,sub,tc,sc,wide).convert("RGB").save(p,quality=85,optimize=True); record(p,form,did,key,style,values,title,sub,note)
for key in sorted({k for _,k,st,*_ in D if st in CUTSTYLES}):
    p=out("layers",key+".webp"); c=cut(key).copy(); c.thumbnail((1200,1200)); c.save(p,quality=88)
    record(p,"layer",key,key,"cutout",sorted({x for _,k,_,_,_,_,vals in D if k==key for x in vals}))
# loops: the head floats while the shape behind it breathes
for did in ("epicurus","athens_herm","alexander","woman_calm","apollo","sphinx","aphrodite_arch","athena_mirror"):
    _,key,style,v,title,sub,values=next(x for x in D if x[0]==did); frames=[]
    for k in range(24):
        t=k/24*math.tau; im,tc,sc=STYLE[style](key,True,v,dy=int(14*math.sin(t)),ds=1+0.035*math.sin(t+math.pi/2))
        frames.append(label(im,title,sub,tc,sc,True).convert("RGB").resize((960,540),Image.LANCZOS))
    p=out("loops",did+".webp"); frames[0].save(p,save_all=True,append_images=frames[1:],duration=125,loop=0,quality=70,method=4)
    record(p,"loop",did,key,style,values,title,sub)
json.dump(index,open(OUT+"/series.json","w"),indent=1)
with open(OUT+"/series.csv","w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(index[0])); w.writeheader()
    for r in index: w.writerow({k:";".join(v) if isinstance(v,list) else v for k,v in r.items()})
print(len(index),dict(collections.Counter(r["form"] for r in index)))
# ---- guide ----
L=["# Greek modern series","",
 "Classical Greek subjects in a modern poster style, laid out for login screens and title slides. Built by `tools/greek_series.py` from CC0 and public-domain sources.","",
 "| Folder | Size | Use |","|---|---|---|",
 "| `desktop/` | 1920x1080 | Titled; the left half is free for a login form above the title |",
 "| `desktop-clean/` | 1920x1080 | Same art with no text |",
 "| `mobile/` | 1080x1920 | Titled; art on top, form at the bottom |",
 "| `layers/` | transparent WebP | Cut-out heads and objects for parallax or your own backgrounds |",
 "| `loops/` | 960x540 animated WebP, 3 s | The object floats over a breathing shape |","",
 "`series.json` and `series.csv` list every file with its culture values, source page and licence.","",
 "## Before you use them","",
 "- **Likenesses:** no ancient portrait of Plato or Aristotle is in this series. Those two, and the other engraved thinkers, are later artists' images. The Socrates gem and the Epicurus head are Roman-period works.",
 "- **Identifications:** names follow the museum or library record. Titles such as BALANCE or PRESENCE are our theme words, not the subject's identity, and no quotes are attributed to anyone.",
 "- **Licences:** sources are CC0 or Public Domain Mark. No credit is required; the captions can be removed by using `desktop-clean/`.",
 "- **Fonts:** Anton and Inter (SIL Open Font License), fetched at build time.","",
 "## Designs","","| Preview | Design | Style | Culture values | Source |","|---|---|---|---|---|"]
for r in index:
    if r["form"]!="desktop": continue
    extra=" + mobile" if r["design"] in MOBILE else ""
    extra+=" + loop" if os.path.exists(f"{OUT}/loops/{r['design']}.webp") else ""
    L.append(f"| <img src=\"assets/greek_modern/{r['file']}\" width=\"320\"> | `{r['design']}`{extra}<br>{r['caption']} | {r['style']} | {', '.join(r['culture_values'])} | [{r['source_license']}]({r['source_page']}) |")
open(ROOT+"/GREEK_MODERN_SERIES.md","w").write("\n".join(L)+"\n")
