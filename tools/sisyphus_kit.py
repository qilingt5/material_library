"""Original artwork for the Sisyphus collection: story panels, elements, scenes, posters, patterns and animated loops.
usage: sisyphus_kit.py fontcache [type ...]   -> assets/sisyphus_kit/{story,elements,scenes,posters,patterns,loops}/*.svg + kit.json
Then: node tools/sisyphus_render.js   (WebP exports). Fonts (SIL OFL) are converted to outlines, so the SVGs need none."""
import sys, os, re, json, math, random, shutil, collections, requests
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sisyphus_art import *
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),".."); OUT=ROOT+"/assets/sisyphus_kit"; FC=sys.argv[1] if len(sys.argv)>1 else "fonts"
FAM={"caps":"Cinzel:wght@600","body":"EB+Garamond:wght@500","ital":"EB+Garamond:ital,wght@1,500","greek":"GFS+Neohellenic:wght@700","mono":"JetBrains+Mono:wght@400","sans":"Oswald:wght@600"}; _F={}
def font(k):
    if k not in _F:
        p=f"{FC}/{k}.ttf"
        if not os.path.exists(p):
            os.makedirs(FC,exist_ok=True); css=requests.get("https://fonts.googleapis.com/css2?family="+FAM[k],timeout=60).text
            open(p,"wb").write(requests.get(re.search(r"url\((https://[^)]+\.ttf)\)",css).group(1),timeout=60).content)
        _F[k]=TTFont(p)
    return _F[k]
def twidth(s,k,size,track=0.0): F=font(k); gs=F.getGlyphSet(); cm=F.getBestCmap(); u=F["head"].unitsPerEm; return (sum(gs[cm.get(ord(c),".notdef")].width+track*u for c in s)-track*u)*size/u
def text(s,k,size,x,y,fill,track=0.0,anchor="mid",maxw=None,extra=""):
    F=font(k); gs=F.getGlyphSet(); cm=F.getBestCmap(); upm=F["head"].unitsPerEm; miss=[c for c in s if ord(c) not in cm]; assert not miss,(k,miss)
    w=twidth(s,k,size,track)
    if maxw and w>maxw: size*=maxw/w; w=maxw
    sc=size/upm; x0=x-(w/2 if anchor=="mid" else w if anchor=="end" else 0); out=""; px=0
    for c in s:
        n=cm[ord(c)]; pen=SVGPathPen(gs,ntos=lambda v:f"{v:.0f}"); gs[n].draw(pen); d=pen.getCommands()
        if d: out+=f'<path transform="translate({px:.0f} 0)" d="{d}"/>'
        px+=gs[n].width+track*upm
    return f'<g transform="translate({f(x0)} {f(y)}) scale({sc:.5f} {-sc:.5f})" fill="{fill}" {extra}>{out}</g>'
def wraptext(s,k,size,x,y,fill,maxw,lead=1.3,anchor="mid"):
    L=[]; cur=""
    for w_ in s.split():
        if cur and twidth(cur+" "+w_,k,size)>maxw: L.append(cur); cur=w_
        else: cur=(cur+" "+w_).strip()
    L.append(cur); return "".join(text(l,k,size,x,y+i*size*lead,fill,anchor=anchor) for i,l in enumerate(L)),len(L)
def svg(w,h,body): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{body}</svg>'
CLAY,CLAY2,GLOSS,RED_,CREAM,GOLD="#d9824a","#b85f2e","#17110d","#7d1f17","#f1e4cb","#d9a441"
def put(x,y,b,s=6.4,flip=False,r=0): return g(b,f"translate({f(x)} {f(y)}) rotate({f(r)}) scale({f2(-s if flip else s)} {f2(s)})")
def clay(w,h,seed=1,hi="#e2935a",lo="#c06a35"):
    u,d=rad([(0,hi,1),(0.6,CLAY,1),(1,lo,1)],0.5,0.42,0.75); return d+rect(0,0,w,h,u)+speckle(w,h,seed,int(w*h/5200),["#8a3f1a","#f3b585","#6b2f12"])
# =============== STORY: twelve panels, 1200 x 1200 ===============
G=1034                                                                                                  # ground line
def frame(body,seed,ground=True):
    W=1200; out=clay(W,W,seed)+(rect(40,G,W-80,14,GLOSS) if ground else "")+body
    out+=rect(0,0,W,40,GLOSS)+rect(0,W-40,W,40,GLOSS)+rect(0,0,40,W,GLOSS)+rect(W-40,0,40,W,GLOSS)
    out+=rect(40,40,W-80,62,CLAY)+tongues(48,44,W-96,52,[GLOSS,RED_])+rect(40,100,W-80,6,GLOSS)
    return out+rect(40,G+12,W-80,W-40-G-12,CLAY)+rect(40,G+12,W-80,6,GLOSS)+meander(52,G+34,W-104,70,GLOSS)
def hillshape(P,seed=3,marks=True,base=G+14,col=GLOSS,line=CLAY,white=CREAM):
    """Vase-painting rock: dark mass under the polyline P with incised contours and white dots."""
    rnd=random.Random(seed); out=poly(P+[(P[-1][0],base),(P[0][0],base)],col)
    if marks:
        def top(x):
            for a,b in zip(P,P[1:]):
                if a[0]<=x<=b[0]: return lerp(a[1],b[1],(x-a[0])/max(1e-6,b[0]-a[0]))
            return base
        for _ in range(int((P[-1][0]-P[0][0])/20)):
            x=rnd.uniform(P[0][0]+30,P[-1][0]-60); t=top(x)+26; 
            if base-t<30: continue
            y=rnd.uniform(t,base-16); w=rnd.uniform(26,70); k=rnd.uniform(8,20)
            if x+w>P[-1][0]-10 or y-k<top(x+w)+18: continue
            out+=path(f"M{f(x)} {f(y)}Q{f(x+w*0.3)} {f(y-k*1.6)} {f(x+w)} {f(y-k*0.4)}",stroke=line,w=2.6)
            if rnd.random()<0.35: out+="".join(circle(x+w*0.3+i*9,y+9-i*2,2.6,white) for i in range(3))
    return out
def plant(x,y,s=1.0,col=GLOSS,seed=1):
    rnd=random.Random(seed); out=path(f"M{f(x)} {f(y)}C{f(x+6*s)} {f(y-40*s)} {f(x-6*s)} {f(y-80*s)} {f(x+4*s)} {f(y-120*s)}",stroke=col,w=4*s)
    for i in range(6): h=20+i*17; sd=1 if i%2 else -1; out+=path(sm([(x,y-h*s),(x+sd*16*s,y-(h+8)*s),(x+sd*26*s,y-(h+22)*s),(x+sd*10*s,y-(h+16)*s)]),col)
    return out
def rosettes(P,col=RED_,r=15): return "".join(rosette(x,y,r,col) for x,y in P)
CALM=dict(foot1=(6,0),foot2=(-5,0))
SEAT=dict(hip=(0,-30),lean=2,foot1=(24,0),foot2=(17,0))
def sisy(pose,**k): return figure(pose,BLACK,**k)
def st_king():
    b=hillshape([(730,G),(765,880),(800,850),(828,700),(900,640),(1010,640),(1064,770),(1110,840),(1160,900)],4)
    b+=g("".join(column(x,0,52,8.5) for x in(-32,-11,11,32))+rect(-42,-59,84,7,GLOSS)+poly([(-46,-59),(46,-59),(0,-80)],RED_,1,f'stroke="{GLOSS}" stroke-width="2"')+circle(0,-66,3.4,CREAM)+rect(-44,-1,88,4,GLOSS),"translate(955 640) scale(2.1)")
    b+=waves(470,760,G-6,34,GLOSS)+g(boat(0,0)+path("M0 -6V-62",stroke=GLOSS,w=2.4)+path("M-30 -58Q0 -64 32 -58Q38 -36 28 -18Q0 -24 -28 -18Q-22 -38 -30 -58Z",CREAM,GLOSS,1.2)+"".join(path(f"M{x} -59Q{x+4} -38 {x} -20",stroke=GLOSS,w=0.7) for x in(-15,0,15)),"translate(610 1006) scale(1.7)")
    b+=put(330,G,robed({**CALM,"hand1":(22,-72),"grip1":"fist","hand2":(24,-96),"hd2":-24,"grip":"open"},front=staff(25,0,-106,top="lotus"),crown=lambda H: rays(H,GOLD,5)))
    return frame(b+inscribe("ΣIΣYΦOΣ",330,210,40,GLOSS,dy=0.03)+rosettes([(560,330),(150,480),(600,560),(1070,300),(840,420)]),1)
def st_saw():
    s=5.5; b=put(1030,410,eagle(0,0),3.3)
    aeg=dict(hip=(0,-50),lean=8,head=4,look=-1,foot1=(17,0),foot2=(-15,0),fa2=22,hand1=(26,-92),hd1=-50,hand2=(-24,-66)); b+=put(870,G,robed(aeg,female=True,skin=CREAM,robe=RED_,over=GLOSS,mantle=False),s)
    zeus=dict(hip=(0,-50),lean=10,foot1=(20,0),foot2=(-20,0),fa2=20,hand1=(33,-66),hd1=6,hand2=(-20,-94),grip="fist"); b+=put(620,G,robed(zeus,front="",back=bolt(-24,-98,24,1.0),crown=lambda H: rays(H,GOLD,6)),s)
    b+=hillshape([(40,820),(110,800),(170,830),(250,800),(330,850),(380,950),(430,G)],8)+put(190,832,robed({**CALM,"lean":14,"hand1":(10,-93),"hd1":-15},mantle=True),3.9)+hillshape([(40,900),(120,850),(230,870),(300,930),(360,G)],9)
    return frame(b+inscribe("ZEYΣ",600,300,38,GLOSS)+inscribe("AIΓINA",812,196,32,GLOSS)+inscribe("ΣIΣYΦOΣ",220,360,32,GLOSS)+rosettes([(430,440),(420,640),(1105,620),(1105,820),(790,260)]),2)
def st_spring():
    b=hillshape([(520,G),(560,840),(610,700),(660,610),(730,590),(760,690),(782,820),(800,G)],11)
    for i in range(6): x=742+i*7; b+=path(f"M{730+i*3} {640+i*4}C{770+i*9} {650+i*4} {790+i*9} {760} {796+i*9} {872}",stroke=CREAM if i%2 else "#e9d2ae",w=6)
    asop=dict(hip=(0,-52),lean=6,foot1=(8,0),foot2=(-7,0),hand1=(34,-70),hd1=10,hand2=(18,-60),grip2="fist"); b+=put(330,G,robed(asop,robe=GLOSS,over=RED_,back=staff(20,0,-112,top="knob"),crown=lambda H: path(sm([add(H["c"],q) for q in((2,-6.6),(6,-11),(4.6,-16),(9.4,-12),(7,-5.4))]),CREAM,CLAY,0.5)+path(sm(H["fillet"],False),stroke=CREAM,w=1.7)))
    b+=put(960,G,robed(dict(hip=(0,-47),lean=26,bend=2,head=-6,foot1=(10,0),foot2=(-14,0),fa2=12,hand1=(26,-40),hand2=(25,-34),hd1=20,hd2=20),front=""),6.0,True)+put(822,G,hydria(0,0),4.4)
    return frame(waves(500,900,G-4,24,CREAM)+b+inscribe("AΣOΠOΣ",330,235,38,GLOSS)+inscribe("ΣIΣYΦOΣ",930,345,38,GLOSS,dy=-0.03)+rosettes([(560,360),(640,470),(1110,520),(150,420)]),3)
def st_chains():
    th=dict(hip=(0,-30),lean=-4,head=16,foot1=(24,0),foot2=(17,0),hand1=(21,-46),hand2=(23,-48),grip="fist")
    b=put(420,G,rect(-14,-25,30,25,GLOSS,extra=f'stroke="{CLAY}" stroke-width=".6"')+rect(-14,-25,30,5,RED_)+figure(th,BLACK,mid=wing((-5,-56),1.0,ang=-18),front=chain([(12,-22),(22,-32),(22,-47),(24,-49)],2.0,CREAM,GLOSS)),6.4)
    b+=put(850,G,figure(dict(hip=(2,-48),lean=-14,head=14,foot1=(24,0),foot2=(-13,0),fa2=0,fa1=-8,hand1=(31,-62),hand2=(36,-60),grip="fist"),BLACK),6.4,True)
    b+=chain([(566,716),(606,712),(640,664),(650,640)],13,CREAM,GLOSS)
    b+=chain([(500,890),(470,950),(380,990),(300,1018)],13,CREAM,GLOSS)
    return frame(b+inscribe("ΘANATOΣ",400,380,40,GLOSS)+inscribe("ΣIΣYΦOΣ",880,270,38,GLOSS)+rosettes([(140,900),(700,480),(1090,560),(1080,860),(640,860)]),4)
def st_charon():
    ch=dict(hip=(0,-30),lean=24,bend=4,head=14,foot1=(22,0),foot2=(15,0)); c=head_paths(skeleton(ch))["c"]; ch.update(hand1=(c[0]+5.5,c[1]+14.5),hd1=-100,hand2=(20,-36),grip="fist")
    b=waves(40,1160,860,44,GLOSS,3)+put(470,800,rect(-9,-26,22,26,RED_,extra=f'stroke="{GLOSS}" stroke-width=".7"')+robed(ch,seated=True,robe=GLOSS,over=RED_,hair=CREAM,crown=lambda H: petasos(H,GLOSS,CLAY)),6.2)+g(boat(0,0),"translate(530 806) scale(6.4)")
    x,y=730,740; b+=path(f"M{x} {y+60}L{x+70} 250",stroke=GLOSS,w=12)
    cx,cy=x+46,430; web="".join(path(f"M{cx} {cy}L{cx+a} {cy+c}",stroke=CREAM,w=2.4) for a,c in((120,-20),(128,60),(96,130),(30,160),(-14,150)))
    for k in(0.35,0.6,0.85): P=[(cx+a*k,cy+c*k) for a,c in((120,-20),(128,60),(96,130),(30,160),(-14,150))]; web+="".join(path(f"M{f(p[0])} {f(p[1])}Q{f((p[0]+q[0])/2*0.92+cx*0.08)} {f((p[1]+q[1])/2*0.92+cy*0.08)} {f(q[0])} {f(q[1])}",stroke=CREAM,w=2.4) for p,q in zip(P,P[1:]))
    b+=web+path(f"M{cx+70} {cy+76}v66",stroke=CREAM,w=2)+circle(cx+70,cy+152,10,GLOSS)+"".join(path(f"M{cx+70} {cy+152}q{sx*16} {dy-10} {sx*22} {dy}",stroke=GLOSS,w=2.6) for sx in(-1,1) for dy in(-8,2,12))
    for x_ in(985,1120): b+=column(x_,G+14,760,56)
    b+=rect(925,250,240,34,GLOSS)
    return frame(b+inscribe("XAPON",420,290,40,GLOSS)+rosettes([(150,420),(640,330),(830,190)]),5,False)
def st_ares():
    ar=dict(hip=(0,-50),lean=8,foot1=(22,0),foot2=(-18,0),fa2=18,hand1=(8,-110),hd1=-60,hand2=(24,-70),grip="fist"); H=head_paths(skeleton(ar))
    sh=circle(22,-60,21,RED_,1,f'stroke="{CLAY}" stroke-width=".8"')+circle(22,-60,18,GLOSS,1,f'stroke="{CLAY}" stroke-width=".5"')+eagle(20,-56,0.5,CREAM,GLOSS,CREAM,CREAM)
    b=put(400,G,figure(ar,BLACK,mid=sh,front=helmet(H)+path("M9.4 -112L42 -84L45.6 -79.6L40 -81.6L8 -109Z",CREAM,GLOSS,0.6)+path("M5.6 -109l7 -6.4",stroke=GLOSS,w=2)))
    b+=put(850,G,figure(dict(hip=(0,-52),lean=-2,head=-8,foot1=(9,0),foot2=(-10,0),hand1=(20,-96),hd1=-60,hand2=(24,-86),hd2=-40),BLACK,mid=wing((-3,-76),0.95,ang=-14)),6.4,True)
    b+=chain([(690,480),(660,560),(664,620)],13,CREAM,GLOSS)+chain([(640,700),(600,790),(650,850)],13,CREAM,GLOSS)+chain([(700,1016),(790,1022),(880,1014)],13,CREAM,GLOSS)
    b+="".join(path(f"M{f(652+math.cos(a)*30)} {f(660+math.sin(a)*30)}L{f(652+math.cos(a)*58)} {f(660+math.sin(a)*58)}",stroke=GOLD,w=7) for a in[i*TAU/9 for i in range(9)])
    return frame(b+inscribe("APEΣ",250,300,40,GLOSS)+inscribe("ΘANATOΣ",760,250,40,GLOSS)+rosettes([(130,540),(130,800),(1100,900),(560,300)]),6)
def st_merope():
    b=""
    for x in(150,690): b+=rect(x,820,46,G-820,GLOSS)+rect(x-8,850,62,16,RED_)+circle(x+23,930,15,CREAM)+rect(x-6,G-24,58,24,GLOSS)
    b+=rect(120,790,650,44,GLOSS)+meander(140,799,610,26,CLAY,th=4)
    b+=path(sm([(150,790),(120,740),(150,660),(220,640),(262,700),(262,790)]),CREAM,GLOSS,5)+"".join(path(f"M{160+i*24} {f(668-i*6)}Q{174+i*22} 730 {168+i*24} 786",stroke=RED_,w=5) for i in range(4))
    man=dict(hip=(0,-14),lean=-42,bend=-2,head=30,hand1=(16,-52),hd1=-30,hand2=(6,-26),foot1=(48,-10),foot2=(46,-8)); b+=put(400,800,figure(man,BLACK,cloth=None,skin=None),6.2)
    cov=[(368,792),(372,716),(430,690),(520,676),(600,664),(664,672),(724,700),(752,744),(748,792)]; b+=path(sm(cov,k=0.9),RED_,CLAY,5)+"".join(path(f"M{400+i*52} {f(700-i*5 if i<5 else 676+(i-5)*22)}Q{418+i*50} 748 {404+i*52} 790",stroke=CLAY,w=4) for i in range(7))+"".join(circle(430+i*50,760,5,CREAM) for i in range(6))
    b+=put(930,G,robed(dict(hip=(0,-52),lean=4,head=14,foot1=(5,0),foot2=(-5,0),hand1=(10,-100),hd1=-120,hand2=(26,-66),hd2=16),female=True,skin=CREAM,robe=GLOSS,over=RED_),6.3,True)
    b+=put(560,G,hydria(0,0),2.9)
    return frame(b+inscribe("MEPOΠE",920,250,38,GLOSS)+inscribe("ΣIΣYΦOΣ",380,330,38,GLOSS,dy=0.03)+rosettes([(640,430),(150,420),(1090,560),(560,560)]),7)
def st_queen():
    b=put(300,G,throne(-2,0)+robed({**SEAT,"hand1":(27,-60),"grip":"fist"},seated=True,crown=polos,front=staff(29,0,-104,top="bident")),6.2)
    b+=put(585,G,robed(dict(hip=(0,-52),lean=2,foot1=(5,0),foot2=(-5,0),hand1=(17,-80),hd1=-62,hand2=(16,-60),grip2="fist"),female=True,skin=CREAM,robe=GLOSS,over=RED_,crown=polos,back=staff(17,0,-88,GLOSS,"none")+path(sm([(17,-88),(14,-93),(17,-101),(20,-93)]),GOLD,GLOSS,0.5)),6.2)
    b+=put(945,G,figure(dict(hip=(0,-46),lean=12,head=-10,foot1=(15,0),foot2=(-15,0),fa2=22,hand1=(29,-68),hd1=-10,hand2=(29,-84),hd2=-34),BLACK),5.9,True)
    b+=column(1118,G,770,50)+rect(1066,240,96,26,GLOSS)
    return frame(b+inscribe("HAIΔEΣ",250,270,36,GLOSS)+inscribe("ΠEPΣEΦONE",620,180,34,GLOSS)+inscribe("ΣIΣYΦOΣ",880,330,36,GLOSS)+rosettes([(440,440),(760,390),(770,930),(110,480)]),8)
def st_hermes():
    he=dict(hip=(0,-50),lean=10,head=2,foot1=(23,0),foot2=(-22,0),fa1=-6,fa2=26,hand1=(-28,-60),hd1=186,elbow=-1,hand2=(27,-72),grip="fist"); H=head_paths(skeleton(he),False,False)
    boots="".join(wing(add(skeleton(he)["an"+k],(-1.5,-2)),0.2,CREAM,GLOSS,CREAM,CREAM,1,10,5) for k in "12")
    b=put(780,G,figure(he,BLACK,beard=False,front=petasos(H)+staff(28,-54,-90,top="herald",lean=4)+boots),6.4)
    old=dict(hip=(0,-48),lean=16,bend=3,head=6,look=-1,foot1=(14,0),foot2=(-16,0),fa2=18,hand1=(33,-60),hd1=6,hand2=(-14,-52),grip="fist"); b+=put(400,G,robed(old,robe=GLOSS,over=RED_,hair=CREAM,back=staff(-15,0,-66,top="none")),6.2)
    b+=circle(180,330,66,GOLD,1,f'stroke="{GLOSS}" stroke-width="6"')+"".join(path(f"M{f(180+math.cos(a)*82)} {f(330+math.sin(a)*82)}L{f(180+math.cos(a)*(108 if i%2 else 122))} {f(330+math.sin(a)*(108 if i%2 else 122))}",stroke=GLOSS,w=7) for i,a in enumerate([k*TAU/16 for k in range(16)]))
    b+=hillshape([(1010,G),(1040,900),(1050,700),(1080,540),(1160,480)],14)+plant(110,G,1.7,GLOSS,2)
    return frame(b+inscribe("HEPMEΣ",800,290,38,GLOSS)+inscribe("ΣIΣYΦOΣ",450,270,34,GLOSS)+rosettes([(600,420),(960,420),(590,880)]),9)
def slope(x0,y0,ang): a=math.radians(ang); return lambda u,v=0: (x0+u*math.cos(a)+v*math.sin(a),y0-u*math.sin(a)+v*math.cos(a))
def on_slope(o,ang,s,b,flip=False): return g(b,f"translate({f(o[0])} {f(o[1])}) rotate({f(-ang)}) scale({f2(-s if flip else s)} {f2(s)})")
def climber(st=BLACK,ph=0.12,R=36,strain=0.5,seed=1,rock="limestone",edge=GLOSS,roll=0,**k): return figure(pusher(R+46+4,R,ph,strain),st,**k)+boulder(R+50,-R*0.93,R,seed,rock,roll,edge=edge,ew=1.1)
def st_stone():
    an=24; P=slope(60,G-10,an); b=hillshape([(40,G+4),P(0),P(960),(1160,P(960)[1]-40)],21)+on_slope(P(470),an,6.0,climber(ph=0.1,R=37,strain=0.7))
    b+=put(180,G-46,robed(dict(hip=(0,-52),lean=2,foot1=(5,0),foot2=(-5,0),hand1=(18,-84),hd1=-40,hand2=(20,-62),hd2=10),female=True,skin=CREAM,robe=GLOSS,over=RED_,crown=polos),4.5)
    return frame(b+inscribe("ΣIΣYΦOΣ",500,270,42,GLOSS,dy=-0.12)+inscribe("ΠEPΣEΦONE",240,420,28,GLOSS)+rosettes([(120,250),(330,560),(760,190)]),10)
def st_fall():
    an=23; P=slope(40,G-6,an); b=hillshape([(40,G+4),P(0),P(930),P(1010,6),(1160,P(1010)[1]+60)],22)
    c=P(330,-206); b+=boulder(c[0],c[1],188,1,"limestone",-70,edge=GLOSS,ew=6)
    for u,v,l in((560,-60,120),(600,-150,150),(585,-240,130),(530,-330,110)): p,q=P(u,v),P(u+l,v); b+=path(f"M{f(p[0])} {f(p[1])}L{f(q[0])} {f(q[1])}",stroke=GLOSS,w=8)
    for i in range(13): r=random.Random(i); p=P(470+r.uniform(-60,330),-r.uniform(4,44)); b+=circle(p[0],p[1],r.uniform(4,11),CREAM,1,f'stroke="{GLOSS}" stroke-width="2.4"')
    man=dict(hip=(0,-50),lean=-6,head=14,foot1=(12,4),foot2=(-11,0),fa1=0,hand1=(22,-102),hd1=-60,hand2=(12,-108),hd2=-84); p=P(955); b+=put(p[0]-6,p[1]+4,figure(man,BLACK),4.1,True)
    return frame(b+inscribe("ΛAAΣ ANAIΔHΣ",470,240,40,GLOSS)+rosettes([(120,400),(330,360),(720,420)]),11)
def st_walk():
    an=20; P=slope(60,G-10,an); b=circle(290,420,140,GOLD,1,f'stroke="{GLOSS}" stroke-width="7"')+"".join(path(f"M{f(290+math.cos(a)*162)} {f(420+math.sin(a)*162)}L{f(290+math.cos(a)*(192 if i%2 else 210))} {f(420+math.sin(a)*(192 if i%2 else 210))}",stroke=GLOSS,w=8) for i,a in enumerate([k*TAU/24 for k in range(24)]))
    b+=hillshape([(40,G+4),(150,G),P(150),P(1000),(1160,P(1000)[1]-30)],23)+boulder(172,G-86,92,1,"limestone",30,edge=GLOSS,ew=5)
    w={**POSES["walk"],"hip":(0,-50.5),"foot1":(17,6.2),"foot2":(-18,-6.6),"fa1":14,"head":4,"lean":-1}; p=P(700); b+=put(p[0],p[1],figure(w,BLACK),5.4,True)
    return frame(b+inscribe("ΣIΣYΦOΣ",980,300,40,GLOSS)+rosettes([(560,300),(1080,440),(520,640)])+plant(*P(960),1.1,GLOSS,5),12)
GLYPH["X"]="M0.4 0L7.6 10M7.6 0L0.4 10"
STORY=[
("01-the-king","The cleverest man in Greece",st_king,"Sisyphus, son of Aeolus, founds Ephyra, the city later called Corinth. He grows rich on two harbours and one narrow strip of land. Homer calls him the craftiest of men, and does not quite mean it as praise.","Homer, Iliad 6.153-155; Apollodorus 1.9.3"),
("02-the-witness","What he saw",st_saw,"One day a god passes with a girl who does not want to go. The god is Zeus. The girl is Aegina, daughter of the river Asopus. From his high rock Sisyphus sees everything.","Pherecydes fr. 119; Apollodorus 3.12.6"),
("03-the-spring","A price in water",st_spring,"The river god comes looking for his daughter. Sisyphus knows who took her, and names his price: a spring for his dry citadel. The rock splits, the water runs, and he tells. Zeus will not forget it.","Pausanias 2.5.1"),
("04-death-in-chains","Death in chains",st_chains,"Zeus sends Thanatos, Death himself, to collect him. Sisyphus is ready. When Death leaves, he is not leaving: he is sitting on a block, wearing the chains he brought.","Pherecydes fr. 119"),
("05-nobody-dies","Nobody dies",st_charon,"With Death locked up, no one can die. The old grow older. The wounded get up again. At the river, the ferryman waits for passengers, and a spider moves into his boat.","Pherecydes fr. 119; the idle ferryman is our addition"),
("06-ares","The god of war complains",st_ares,"A world without death is no use to Ares. He breaks the chains, sets Thanatos free, and hands Sisyphus over to him.","Pherecydes fr. 119"),
("07-merope","One last instruction",st_merope,"Sisyphus has already spoken to Merope, his wife. No funeral, he told her. No offerings. No coin. She thinks this is strange, and does as he asks.","Pherecydes fr. 119"),
("08-the-complaint","A complaint to the queen",st_queen,"Below, he is indignant. Look how my wife has treated me! Let me go up, only to scold her, and I will come straight back. The rulers of the dead find this reasonable.","Theognis 702-712; Pherecydes fr. 119"),
("09-hermes","Back in the sun, for a while",st_hermes,"He does not come straight back. He lives for years, until he is old and his beard is white. In the end Hermes takes him by the wrist.","Pherecydes fr. 119; Hermes as escort is a later version"),
("10-the-stone","The stone",st_stone,"This time they give him work, so that he cannot think of leaving. One hill. One stone. When the stone rests at the top, he will be done.","Homer, Odyssey 11.593-596"),
("11-the-shameless-stone","The shameless stone",st_fall,"Just as it is about to tip over the crest, the weight turns it back, and down to the plain it rolls again, the shameless stone.","Homer, Odyssey 11.596-598"),
("12-the-walk-down","The walk down",st_walk,"So he goes back down for it. The hill is quiet. His hands are free. For as long as the walk lasts, nothing is asked of him, and the view is very good.","After an idea in Albert Camus, The Myth of Sisyphus (1942)"),
]

# =============== ELEMENTS (1000 x 1000, transparent) ===============
def E(b,s=7.6,x=500,y=900,flip=False): return lambda: put(x,y,b() if callable(b) else b,s,flip)
def e_stone(rock,seed,roll=0,**k): return lambda: f'<ellipse cx="500" cy="884" rx="290" ry="30" fill="#000000" opacity="0.18"/>'+boulder(500,520,400,seed,rock,roll,**k)
def e_push(st): return lambda: put(285,840,climber(st,ph=0.1,R=38,strain=0.6,edge=GLOSS if st is BLACK else CREAM),5.3)
THAN=dict(hip=(0,-50),lean=2,foot1=(12,0),foot2=(-12,0),fa2=12,hand1=(26,-70),hd1=10,hand2=(20,-64))
def e_thanatos(): return figure(THAN,BLACK,mid=wing((-3,-76),0.92,ang=-4))
def e_bound(): return rect(-14,-25,30,25,GLOSS)+rect(-14,-25,30,5,RED_)+figure(dict(hip=(0,-30),lean=-4,head=16,foot1=(24,0),foot2=(17,0),hand1=(21,-46),hand2=(23,-48),grip="fist"),BLACK,mid=wing((-5,-56),0.95,ang=-18),front=chain([(12,-22),(22,-32),(22,-47),(24,-49)],2.0,CREAM,GLOSS))
def e_zeus(): return robed(dict(hip=(0,-50),lean=8,foot1=(20,0),foot2=(-20,0),fa2=20,hand1=(30,-74),hd1=0,hand2=(-20,-94),grip2="fist"),back=bolt(-24,-98,24,1.0),crown=lambda H: rays(H,GOLD,6))
def e_hades(): return throne(-2,0)+robed({**SEAT,"hand1":(27,-60),"grip":"fist"},seated=True,crown=polos,front=staff(29,0,-104,top="bident"))
def e_perse(): return robed(dict(hip=(0,-52),lean=2,foot1=(5,0),foot2=(-5,0),hand1=(20,-84),hd1=-50,hand2=(16,-60),grip2="fist"),female=True,skin=CREAM,robe=GLOSS,over=RED_,crown=polos,back=staff(17,0,-88,GLOSS,"none")+path(sm([(17,-88),(14,-93),(17,-101),(20,-93)]),GOLD,GLOSS,0.5))
def e_merope(): return robed(dict(hip=(0,-52),lean=4,head=14,foot1=(5,0),foot2=(-5,0),hand1=(10,-100),hd1=-120,hand2=(26,-66),hd2=16),female=True,skin=CREAM,robe=GLOSS,over=RED_)
def e_asopos(): return robed(dict(hip=(0,-52),lean=6,foot1=(8,0),foot2=(-7,0),hand1=(34,-70),hd1=10,hand2=(18,-60),grip2="fist"),robe=GLOSS,over=RED_,back=staff(20,0,-108,top="knob"),crown=lambda H: path(sm([add(H["c"],q) for q in((2,-6.6),(6,-11),(4.6,-16),(9.4,-12),(7,-5.4))]),CREAM,CLAY,0.5)+path(sm(H["fillet"],False),stroke=CREAM,w=1.7))
def e_hermes():
    he=dict(hip=(0,-50),lean=8,head=0,foot1=(21,0),foot2=(-22,0),fa1=-6,fa2=26,hand1=(27,-70),hand2=(-20,-62),grip="fist"); S=skeleton(he); return figure(he,BLACK,beard=False,front=petasos(head_paths(S,False,False))+staff(29,-52,-88,top="herald",lean=4)+"".join(wing(add(S["an"+k],(-1.5,-2)),0.2,CREAM,GLOSS,CREAM,CREAM,1,10,5) for k in "12"))
def e_ares(): ar=dict(hip=(0,-50),lean=6,foot1=(18,0),foot2=(-18,0),fa2=18,hand1=(20,-84),hand2=(24,-66),grip="fist"); return figure(ar,BLACK,mid=circle(24,-58,21,RED_,1,f'stroke="{CLAY}" stroke-width=".8"')+circle(24,-58,18,GLOSS,1,f'stroke="{CLAY}" stroke-width=".5"')+eagle(22,-54,0.5,CREAM,GLOSS,CREAM,CREAM),front=staff(23,0,-104,top="spear")+helmet(head_paths(skeleton(ar))))
def e_orpheus(): return robed(dict(hip=(0,-52),lean=-2,head=-14,foot1=(8,0),foot2=(-6,0),hand1=(20,-70),hd1=-60,hand2=(24,-66),hd2=-80),beard=False,robe=CREAM,over=RED_,mantle=False,pattern="plain",front="",back="",crown=lambda H: "".join(circle(lerp(H["fillet"][0][0],H["fillet"][2][0],i/6),lerp(H["fillet"][0][1],H["fillet"][2][1],i/6)-1.4+abs(i-3)*0.5,1.3,"#6f8a4a") for i in range(7)))+lyre(24,-66,0.95,12)
def e_charon(): ch=dict(hip=(0,-30),lean=24,bend=4,head=14,foot1=(22,0),foot2=(15,0)); c=head_paths(skeleton(ch))["c"]; ch.update(hand1=(c[0]+5.5,c[1]+14.5),hd1=-100,hand2=(20,-36),grip="fist"); return g(rect(-9,-26,22,26,RED_,extra=f'stroke="{GLOSS}" stroke-width=".7"')+robed(ch,seated=True,robe=GLOSS,over=RED_,hair=CREAM,crown=lambda H: petasos(H,GLOSS,CLAY)),"translate(-10 -1)")+path("M32 6L42 -84",stroke=GLOSS,w=1.9)+boat(0,0)
def sitter(st=BLACK,rock="limestone",seed=4,edge=GLOSS,R=24): return boulder(0,-R*0.94,R,seed,rock,0,edge=edge,ew=1)+figure(dict(hip=(1,-2*R*0.94-5),lean=20,bend=3,head=-8,foot1=(27,0),foot2=(21,-1),hand1=(23,-50),hand2=(25,-46)),st)
def e_sit(): return sitter()
def e_krater():
    b=path("M300 880H700L660 840Q560 820 560 770H440Q440 820 340 840Z",GLOSS)+path("M210 250C200 330 230 420 300 520C360 620 420 700 440 772H560C580 700 640 620 700 520C770 420 800 330 790 250Z",CLAY,GLOSS,10)
    c=uid(); b+=f'<defs><clipPath id="{c}"><path d="M210 250C200 330 230 420 300 520C360 620 420 700 440 772H560C580 700 640 620 700 520C770 420 800 330 790 250Z"/></clipPath></defs><g clip-path="url(#{c})">'+rect(200,560,600,230,GLOSS)+rect(200,240,600,44,GLOSS)+meander(214,292,580,38,GLOSS)+on_slope((400,548),12,2.0,climber(ph=0.1,R=34,strain=0.6))+poly([(200,580),(200,556),(820,424),(820,580)],GLOSS)+"".join(poly([(410+i*30,772),(425+i*30,640),(440+i*30,772)],CLAY) for i in range(6))+"</g>"
    return b+path("M180 210H820Q836 250 790 258H210Q164 250 180 210Z",GLOSS)+path("M262 470C170 470 150 380 176 330C190 300 220 330 214 356C204 400 230 420 262 424Z",GLOSS)+path("M738 470C830 470 850 380 824 330C810 300 780 330 786 356C796 400 770 420 738 424Z",GLOSS)
def e_ring():
    out=circle(500,500,430,"none",1,f'stroke="{GLOSS}" stroke-width="12"')+circle(500,500,330,"none",1,f'stroke="{GLOSS}" stroke-width="12"')
    for i in range(26): out+=g(meander(-46,-36,92,72,GLOSS,1,11),f"rotate({i*360/26:.2f} 500 500) translate(500 120)")
    return out
def e_border(kind):
    fn={"meander":lambda: rect(0,410,1000,14,GLOSS)+meander(10,440,980,110,GLOSS)+rect(0,576,1000,14,GLOSS),"palmette":lambda: palmettes(60,420,880,160,GLOSS,RED_,4)+rect(0,604,1000,12,GLOSS),
        "tongue":lambda: rect(0,400,1000,12,GLOSS)+tongues(4,420,992,120,[GLOSS,RED_]),"wave":lambda: waves(0,1000,560,1000/11.2,GLOSS)}[kind]; return fn
def e_hill(): P=slope(60,880,30); return hillshape([(40,884),P(0),P(820),P(900,16),(960,560)],5,base=900,line=CLAY)
def e_chain(): return chain([(60,420),(260,560),(500,620),(740,560),(940,420)],38,"#2a2420",CREAM)
ELEMENTS=[
("sisyphus-push-black-figure","Sisyphus pushing his stone, black-figure",e_push(BLACK)),("sisyphus-push-red-figure","Sisyphus pushing his stone, red-figure (for dark grounds)",e_push(RED)),
("sisyphus-brace","Low brace, no stone: place your own object in front of his hands",E(lambda: figure(POSES["brace"]),7.4,520)),("sisyphus-press","Pressing upwards with both arms, no stone",E(lambda: figure(POSES["press"]),7.6,470)),
("sisyphus-walk","Walking down, hands free",E(lambda: figure(POSES["walk"]),7.8,500,900)),("sisyphus-watch","Arms up, watching the stone go",E(lambda: figure(dict(hip=(0,-50),lean=-6,head=14,foot1=(12,0),foot2=(-12,0),hand1=(22,-102),hd1=-60,hand2=(12,-108),hd2=-84)),7.2,480)),
("sisyphus-rest","Sitting on the stone, as Ovid has it",E(e_sit,8.4,440)),("sisyphus-king","As king, with staff and crown",E(lambda: robed({**CALM,"hand1":(22,-72),"grip1":"fist","hand2":(24,-96),"hd2":-24},front=staff(25,0,-106,top="lotus"),crown=lambda H: rays(H,GOLD,5)),7.2,440,910)),
("sisyphus-old","Old, white-haired, leaning on a stick",E(lambda: robed(dict(hip=(0,-48),lean=18,bend=4,head=0,foot1=(8,0),foot2=(-8,0),hand1=(24,-52),grip1="fist"),robe=GLOSS,over=RED_,hair=CREAM,front=staff(25,0,-56,top="none")),8,470)),
("thanatos","Thanatos, winged Death",E(e_thanatos,6.6,590)),("thanatos-bound","Death sitting in chains",E(e_bound,8.2,590)),("zeus","Zeus with thunderbolt",E(e_zeus,7.6,500)),("hades","Hades enthroned with bident",E(e_hades,7.6,470,900)),
("persephone","Persephone with torch",E(e_perse,7.6,450)),("merope","Merope, listening",E(e_merope,7.6,470)),("asopus","The river god Asopus",E(e_asopos,7.4,430)),("hermes","Hermes with herald's staff and winged feet",E(e_hermes,7.6,490)),
("ares","Ares with helmet, shield and spear",E(e_ares,7.2,470)),("orpheus","Orpheus with lyre",E(e_orpheus,7.8,450)),("charon","Charon waiting in his boat",E(e_charon,7.6,490,760)),("eagle","The eagle of Zeus",lambda: put(540,700,eagle(0,0),10.8)),
("stone-limestone","Limestone boulder",e_stone("limestone",1)),("stone-basalt","Basalt boulder",e_stone("basalt",2)),("stone-marble","Marble boulder",e_stone("marble",3)),("stone-granite","Granite boulder",e_stone("granite",4)),("stone-moss","Mossy boulder: the one that stopped rolling",e_stone("moss",9)),
("stone-gold","Gold boulder",e_stone("gold",6)),("stone-obsidian","Obsidian boulder",e_stone("obsidian",7)),("stone-ember","Glowing boulder",e_stone("ember",8)),("stone-kintsugi","Dark stone mended with gold seams",e_stone("basalt",5,0,veins="#e8bd55")),("stone-inked","Vase-painted boulder with incised lines",e_stone("limestone",1,edge=GLOSS,ew=13)),
("krater","Mixing bowl painted with the push",e_krater),("hill","Vase-painted hillside",e_hill),("chains","Slack chain",e_chain),("meander-ring","Meander ring for seals and tondos",e_ring),("border-meander","Meander band (tiles sideways)",e_border("meander")),("border-palmette","Palmette and lotus band",e_border("palmette")),("border-tongue","Tongue band (tiles sideways)",e_border("tongue")),("border-wave","Running wave band (tiles sideways)",e_border("wave")),
]
# =============== SCENES: login backgrounds (desktop art right, mobile art top) ===============
def sil(col,line=None): return dict(skin=col,line=line or col,cloth=col,hair=col,accent=line or col,w=0.45)
def mount(w,h,desk,an=22):
    """A long straight climb. Returns contact point, scale, and the hill outline points."""
    if desk: o=(w*0.555,h*0.80); s=h*0.0031; P=slope(o[0],o[1],an); L=[(-40,h*0.985),(w*0.16,h*0.975),(w*0.33,h*0.95)]+[P(u) for u in(-120,0,150,300,450,600,760)]+[(w*1.02,P(900)[1]+10)]
    else: o=(w*0.27,h*0.545); s=w*0.0034; P=slope(o[0],o[1],an); L=[(-40,h*0.625),(w*0.05,h*0.605)]+[P(u) for u in(-60,40,200,360,520,700)]+[(w*1.05,P(900)[1]+30)]
    return o,s,L
def hillpath(L,w,h): return smooth(L,False,0.9)+f"L{w+60} {h+60}L-60 {h+60}Z"
def ridge(w,y,amp,seed,n=14,h=0):
    rnd=random.Random(seed); return [(-60+i*(w+120)/n,y-amp*(0.25+0.75*rnd.random())*(1 if i%2 else 0.35)) for i in range(n+1)]
def stars(w,h,seed,n,ymax=1.0,cols=("#ffffff","#cfe0ff","#ffeec8")):
    rnd=random.Random(seed); return "".join(circle(rnd.uniform(0,w),rnd.uniform(0,h*ymax),rnd.choice((0.9,1.2,1.6,2.4)),rnd.choice(cols),round(rnd.uniform(0.35,0.95),2)) for _ in range(n))
def S_attic(w,h,d):
    o,s,L=mount(w,h,d,20); b=clay(w,h,3); e=h*0.075 if d else w*0.09
    b+=path(hillpath(L,w,h),GLOSS); rnd=random.Random(6)
    for _ in range(90 if d else 120):
        x=rnd.uniform(0,w); a=max((p for p in L if p[0]<=x),key=lambda p:p[0]); c=min((p for p in L if p[0]>x),key=lambda p:p[0]); y=lerp(a[1],c[1],(x-a[0])/(c[0]-a[0]))+rnd.uniform(30,h*0.5); k=rnd.uniform(30,80)
        if y<h-e*1.6: b+=path(f"M{f(x)} {f(y)}Q{f(x+k*0.3)} {f(y-k*0.35)} {f(x+k)} {f(y-k*0.08)}",stroke=CLAY,w=2.6,op=0.85)
    b+=on_slope(o,20,s,climber(ph=0.1,R=39,strain=0.7))
    b+=inscribe("ΣIΣYΦOΣ",o[0]+(-60 if d else 60),o[1]-s*(112 if d else 118),s*11,GLOSS,dy=-0.1)
    for yy in(0,): b+=rect(0,0,w,e*0.22,GLOSS)+rect(0,e*0.22,w,e*0.9,CLAY)+tongues(0,e*0.3,w,e*0.62,[GLOSS,RED_])+rect(0,e*0.98,w,e*0.1,GLOSS)
    return b+rect(0,h-e*1.5,w,e*1.5,CLAY)+rect(0,h-e*1.5,w,e*0.1,GLOSS)+meander(e*0.2,h-e*1.25,w-e*0.4,e*0.82,GLOSS)+rect(0,h-e*0.24,w,e*0.24,GLOSS)
def S_tondo(w,h,d):
    u,dd=rad([(0,"#2b2019",1),(0.6,"#17110d",1),(1,"#0b0806",1)],0.68 if d else 0.5,0.4,0.8); b=dd+rect(0,0,w,h,u); cx,cy,R=(w*0.69,h*0.5,h*0.43) if d else (w*0.5,h*0.335,w*0.43)
    n=34; b+=circle(cx,cy,R,"none",1,f'stroke="{CLAY}" stroke-width="{f(R*0.012)}"')+circle(cx,cy,R*0.83,"none",1,f'stroke="{CLAY}" stroke-width="{f(R*0.012)}"')
    for i in range(n): b+=g(meander(-R*0.081,-R*0.06,R*0.162,R*0.115,CLAY,1,R*0.017),f"rotate({i*360/n:.2f} {f(cx)} {f(cy)}) translate({f(cx)} {f(cy-R*0.917)})")
    c=uid(); b+=f'<defs><clipPath id="{c}"><circle cx="{f(cx)}" cy="{f(cy)}" r="{f(R*0.815)}"/></clipPath></defs>'; an=17; s=R*0.0091; o=(cx-R*0.24,cy+R*0.44); P=slope(o[0],o[1],an)
    a,q=P(-R*1.5,R*0.02),P(R*1.8,R*0.02); inner=poly([a,q,(q[0],cy+R*1.2),(a[0],cy+R*1.2)],"#2a1810")+path(f"M{f(a[0])} {f(a[1])}L{f(q[0])} {f(q[1])}",stroke=CLAY,w=R*0.014)
    inner+=on_slope(o,an,s,climber(RED,0.1,37,0.6,rock="terracotta",edge=GLOSS))+inscribe("ΣIΣYΦOΣ",cx-R*0.3,cy-R*0.58,R*0.07,CLAY,dy=-0.12)
    inner+=meander(cx-R*0.5,cy+R*0.62,R,R*0.075,CLAY,8,R*0.012)
    return b+f'<g clip-path="url(#{c})">{inner}</g>'
def S_dawn(w,h,d):
    o,s,L=mount(w,h,d,22); u,b=lin([(0,"#1c2140",1),(0.34,"#5a3a68",1),(0.6,"#d6636a",1),(0.8,"#f7a65c",1),(1,"#ffd98f",1)],0,0,0,1); b+=rect(0,0,w,h,u); P=slope(o[0],o[1],22); c=P(s*(39+50),-s*39*0.93)
    b+=glow(c[0]+s*14,c[1]-s*16,h*0.62 if d else w*0.95,"#ffe3a0",0.85)+circle(c[0]+s*14,c[1]-s*16,s*78,"#fff0c2",0.96)+stars(w,h,5,90,0.3)
    for i,(y,a,col) in enumerate(((0.66,0.20,"#c9606f"),(0.74,0.17,"#93466a"),(0.83,0.14,"#5d305a"))): R=ridge(w,h*(y if d else y*0.74),h*a*(1 if d else 0.7),40+i,16-i*2); b+=path("M"+"L".join(f"{f(x)} {f(yy)}" for x,yy in R)+f"L{w+60} {h+60}L-60 {h+60}Z",col,op=0.92)
    b+=path(hillpath(L,w,h),"#24142c")+on_slope(o,22,s,climber(sil("#1a0e22","#7b3f56"),0.1,39,0.6,rock=("#9a5563","#4a2a42","#1a0e22"),edge=None))
    return b+path(smooth(L,False,0.9),stroke="#f49a62",w=3,op=0.5)
def S_stars(w,h,d):
    u,b=lin([(0,"#050a1f",1),(0.55,"#122452",1),(1,"#2b4a7e",1)]); b+=rect(0,0,w,h,u); rnd=random.Random(3); o,s,L=mount(w,h,d,20); s*=1.16; o=(o[0]-(20 if d else 40),o[1]-(20 if d else 60))
    for _ in range(60): t=rnd.random(); b+=glow(w*(-0.05+1.1*t)+rnd.uniform(-60,60),h*(0.62-0.5*t)+rnd.uniform(-70,70),rnd.uniform(150,300),"#7fa2e8",0.05)
    b+=stars(w,h,8,520 if d else 480)
    pose=pusher(39+50,39,0.1,0.6); S=skeleton(pose); H=head_paths(S); c=(39+50,-39*0.93); T=lambda p: add(o,rot((p[0]*s,p[1]*s),-20))
    ring=[T((c[0]+39*math.cos(a),c[1]+39*math.sin(a))) for a in[TAU*i/10+0.2 for i in range(10)]]; J={k:T(S[k]) for k in("hip","neck","sh","el1","wr1","el2","wr2","kn1","an1","kn2","an2")}; J["head"]=T(H["c"])
    toe=lambda k: T(add(S["an"+k],rot((9,3.4),S["p"]["fa"+k]))); J["t1"],J["t2"]=toe("1"),toe("2")
    E_=[("head","neck"),("neck","sh"),("sh","el1"),("el1","wr1"),("sh","el2"),("el2","wr2"),("sh","hip"),("hip","kn1"),("kn1","an1"),("an1","t1"),("hip","kn2"),("kn2","an2"),("an2","t2")]
    ln="".join(f"M{f(J[a][0])} {f(J[a][1])}L{f(J[q][0])} {f(J[q][1])}" for a,q in E_)+"M"+"L".join(f"{f(x)} {f(y)}" for x,y in ring)+"Z"+"".join(f"M{f(ring[i][0])} {f(ring[i][1])}L{f(ring[j][0])} {f(ring[j][1])}" for i,j in((1,4),(4,8),(8,1)))
    P1,P2=T((-120,4)),T((190,4)); ln+=f"M{f(P1[0])} {f(P1[1])}L{f(P2[0])} {f(P2[1])}"
    b+=path(ln,stroke="#a9c6ff",w=2.0,op=0.62)
    for i,p in enumerate(list(J.values())+ring+[P1,P2]): r=(5.2,3.8,4.6)[i%3]*(h/1080 if d else 1.0); b+=glow(p[0],p[1],r*5.5,"#cfe0ff",0.7)+circle(p[0],p[1],r,"#ffffff")
    for i,(y,a,col) in enumerate(((0.93,0.10,"#16264d"),(1.0,0.11,"#0a1430"))): R=ridge(w,h*(y if d else 0.70+i*0.07),h*a*(1 if d else 0.6),70+i,18-i*4); b+=path("M"+"L".join(f"{f(x)} {f(yy)}" for x,yy in R)+f"L{w+60} {h+60}L-60 {h+60}Z",col)
    return b
def blob(cx,cy,rx,ry,seed,n=16,j=0.10): rnd=random.Random(seed); return [(cx+rx*(1+rnd.uniform(-j,j))*math.cos(TAU*i/n),cy+ry*(1+rnd.uniform(-j,j))*math.sin(TAU*i/n)) for i in range(n)]
def S_paper(w,h,d):
    cx,cy=(w*0.68,h*0.49) if d else (w*0.5,h*0.33); u,b=rad([(0,"#ffd9a0",1),(0.35,"#f08a5d",1),(1,"#7a2f5b",1)],cx/w,cy/h,0.42 if d else 0.5); b+=rect(0,0,w,h,u); k=(h if d else w)/1080; an=17
    def lay(pts,col,dy=9,op=0.34): q=smooth(pts,True,0.95) if isinstance(pts,list) else pts; return path(q,"#1a0826",op=op,extra=f'transform="translate(0 {f(dy*k)})"')+path(q,col)
    far=[(cx-430*k,cy+170*k),(cx-300*k,cy-30*k),(cx-210*k,cy+60*k),(cx-60*k,cy-150*k),(cx+90*k,cy+20*k),(cx+230*k,cy-110*k),(cx+430*k,cy+80*k),(cx+520*k,cy+480*k),(cx-520*k,cy+480*k)]
    b+=path("M"+"L".join(f"{f(x)} {f(y)}" for x,y in far)+"Z","#d96a5b")
    b+=g("".join(column(x,0,64,9,"#8e3a5e","#8e3a5e","#8e3a5e") for x in(-30,-10,10,30))+rect(-40,-72,80,8,"#8e3a5e")+poly([(-44,-72),(44,-72),(0,-94)],"#8e3a5e"),f"translate({f(cx-250*k)} {f(cy+168*k)}) scale({f2(2.0*k)})")
    b+=put(cx-330*k,cy+186*k,robed(dict(hip=(0,-52),lean=2,foot1=(5,0),foot2=(-5,0),hand1=(20,-84),hd1=-50),st=sil("#5d2350"),female=True,skin="#5d2350",robe="#5d2350",over="#5d2350",crown=lambda H: polos(H,"#5d2350","#5d2350"),pattern="plain"),1.7*k)
    o=(cx-70*k,cy+212*k); P=slope(o[0],o[1],an); hl=[(cx-560*k,cy+300*k),(cx-300*k,cy+276*k)]+[P(q*k) for q in(-70,40,160,280,400,540)]+[(cx+600*k,cy+40*k)]
    b+=path(hillpath(hl,w,h),"#1a0826",op=0.3,extra=f'transform="translate(0 {f(-9*k)})"')+path(hillpath(hl,w,h),"#5d2350")+on_slope(o,an,2.5*k,climber(sil("#2a0f35","#8e3a5e"),0.1,38,0.6,rock=("#ffe7bd","#f2b27a","#a84a55"),edge=None))
    wy=cy+232*k; b+=path(hillpath([(-40,wy),(w*0.3,wy-14*k),(w*0.6,wy+8*k),(w*0.85,wy-10*k),(w+40,wy)],w,h),"#3b1a49")+waves(cx-520*k,cx+520*k,wy+38*k,26*k,"#a45a86",2)+g(boat(0,0,1,"#2a0f35","#a45a86","#a45a86","#f2b27a"),f"translate({f(cx+90*k)} {f(wy+6*k)}) scale({f2(1.5*k)})")
    cols=["#6b2a5e","#4b2060","#33205c","#221a4e","#171540"]
    for i,c in enumerate(cols):                                                                         # cave mouths, each a sheet with a hole
        q=smooth(blob(cx,cy,(400+i*(95 if d else 58))*k,(330+i*(62 if d else 95))*k,20+i,17,0.085),True,0.95); full=f"M-60 -60H{w+60}V{h+60}H-60Z"
        b+=f'<path d="{full}{q}" fill="#0c0420" fill-rule="evenodd" opacity="0.36" transform="translate(0 {f(12*k)})"/><path d="{full}{q}" fill="{c}" fill-rule="evenodd"/>'
    rnd=random.Random(2)
    for i in range(16): x=rnd.uniform(0,w); L_=rnd.uniform(60,190)*k; b+=poly([(x-16*k,-4),(x+18*k,-4),(x+2*k,L_)],"#120f36")
    return b
def bar(a,b_,w_,col): u=norm(sub(b_,a)); n=perp(u); return poly([add(a,n,w_/2),add(b_,n,w_/2),add(b_,n,-w_/2),add(a,n,-w_/2)],col)
def S_wedge(w,h,d):
    b=rect(0,0,w,h,"#efe6d2")+speckle(w,h,4,int(w*h/6000),["#cbbd9c","#fff8e6"],(0.6,1.8),(0.2,0.5)); an=27; o=(w*0.50,h*0.86) if d else (w*0.16,h*0.565); k=(h if d else w)/1080; P=slope(o[0],o[1],an)
    a=P(-240*k); q=P(1300*k); b+=poly([a,q,(q[0],h+20) if d else (q[0],P(-240*k)[1]),(a[0],h+20) if d else (a[0]-1,a[1])],"#141414")
    if not d: b+=rect(0,h*0.72,w,h,"#efe6d2",0,0)
    c=P(430*k,-212*k); b+=circle(c[0],c[1],212*k,"#d3281e")+circle(c[0],c[1],150*k,"none",1,f'stroke="#efe6d2" stroke-width="{f(3*k)}" opacity="0.5"')
    hip=P(20*k,-150*k); sh_=P(150*k,-285*k); b+=bar(hip,sh_,50*k,"#141414")+circle(*P(196*k,-352*k),34*k,"#141414")+bar(sh_,P(258*k,-228*k),22*k,"#141414")+bar(sh_,P(248*k,-318*k),22*k,"#7c7a74")+bar(hip,P(80*k,-70*k),32*k,"#7c7a74")+bar(P(80*k,-74*k),P(52*k,0),26*k,"#7c7a74")+bar(hip,P(-70*k,-66*k),34*k,"#141414")+bar(P(-70*k,-68*k),P(-150*k,0),28*k,"#141414")
    for i,(v,l,t_) in enumerate(((-520,700,14),(-560,480,6),(-590,880,3))): b+=bar(P(120*k,v*k),P((120+l)*k,v*k),t_*k,["#141414","#d3281e","#141414"][i])
    for i in range(6): b+=bar(P((700+i*36)*k,-20*k),P((700+i*36)*k,-150*k),9*k,"#141414" if i%2 else "#7c7a74")
    return b
def S_blueprint(w,h,d):
    BG,LN="#123c73","#dbe9ff"; u,b=rad([(0,"#1b4f92",1),(1,"#0d2f5e",1)],0.6,0.4,0.8); b+=rect(0,0,w,h,u); k=(h if d else w)/1080; st=40*k
    b+=path("".join(f"M{f(i*st)} 0V{h}" for i in range(1,int(w/st)+1))+"".join(f"M0 {f(i*st)}H{w}" for i in range(1,int(h/st)+1)),stroke=LN,w=1,op=0.11)+path("".join(f"M{f(i*st*5)} 0V{h}" for i in range(1,int(w/st/5)+1))+"".join(f"M0 {f(i*st*5)}H{w}" for i in range(1,int(h/st/5)+1)),stroke=LN,w=1.4,op=0.16)
    an=20; o=(w*0.545,h*0.80) if d else (w*0.27,h*0.50); s=2.75*k; P=slope(o[0],o[1],an); A,B_=P(-190*k),P(720*k); C_=(B_[0],A[1]); lw=3*k
    b+=path(f"M{f(A[0])} {f(A[1])}L{f(B_[0])} {f(B_[1])}V{f(C_[1])}Z",stroke=LN,w=lw)+path("".join(f"M{f(lerp(A[0],C_[0],i/26))} {f(A[1])}l{f(-14*k)} {f(16*k)}" for i in range(1,27)),stroke=LN,w=1.4*k,op=0.7)
    b+=on_slope(o,an,s,figure(pusher(39+50,39,0.1,0.6),dict(skin="#16467f",line=LN,cloth="#1f5597",hair="#16467f",accent=LN,w=0.6)))
    c=P(s*89,-s*39*0.93); R=s*37; b+=circle(c[0],c[1],R,"#16467f",1,f'stroke="{LN}" stroke-width="{f(lw)}"')+circle(c[0],c[1],R*0.86,"none",1,f'stroke="{LN}" stroke-width="{f(1.3*k)}" stroke-dasharray="{f(9*k)} {f(7*k)}"')+path(f"M{f(c[0]-R*1.15)} {f(c[1])}H{f(c[0]+R*1.15)}M{f(c[0])} {f(c[1]-R*1.15)}V{f(c[1]+R*1.15)}",stroke=LN,w=1.2*k,op=0.8,extra=f'stroke-dasharray="{f(22*k)} {f(6*k)} {f(4*k)} {f(6*k)}"')
    def arrow(p,q,lab,dx=0,dy=0,col="#ffd37a"): v=norm(sub(q,p)); n=perp(v); return path(f"M{f(p[0])} {f(p[1])}L{f(q[0])} {f(q[1])}",stroke=col,w=3.4*k)+poly([q,add(add(q,v,-20*k),n,8*k),add(add(q,v,-20*k),n,-8*k)],col)+text(lab,"mono",26*k,q[0]+dx*k,q[1]+dy*k,col)
    ca,sa=math.cos(math.radians(an)),math.sin(math.radians(an)); b+=arrow(c,(c[0],c[1]+R*1.5),"mg",30,-4)+arrow(c,(c[0]+R*1.62*ca,c[1]-R*1.62*sa),"F = mg sin θ",(118 if d else 0),(8 if d else -26))+arrow(c,(c[0]-R*1.45*sa,c[1]-R*1.45*ca),"N",-4,-16)
    b+=path(f"M{f(A[0]+120*k)} {f(A[1])}A{f(120*k)} {f(120*k)} 0 0 0 {f(A[0]+120*k*ca)} {f(A[1]-120*k*sa)}",stroke=LN,w=2*k)+text("θ = 20°","mono",24*k,A[0]+184*k,A[1]-16*k,LN)
    yb=A[1]+58*k; b+=path(f"M{f(A[0])} {f(yb-14*k)}V{f(yb+14*k)}M{f(C_[0])} {f(yb-14*k)}V{f(yb+14*k)}M{f(A[0])} {f(yb)}H{f(C_[0])}",stroke=LN,w=1.6*k)+text("NET WORK PER CYCLE: 0 J","mono",25*k,(A[0]+C_[0])/2,yb+36*k,LN)
    tx,ty=(w*0.955,h*0.085) if d else (w*0.94,h*0.06); L=[("THE HILL, SECTION A-A'",30),("CYCLES COMPLETED: ∞",22),("REVISION: AGAIN",22)]
    if not d: L=[(a_,q_*1.05) for a_,q_ in L]
    for i,(t_,z) in enumerate(L): b+=text(t_,"mono",z*k,tx,ty+i*36*k,LN,anchor="end")
    return b
def S_redhill(w,h,d):
    u,b=lin([(0,"#123a66",1),(0.22,"#3f7fae",1),(0.5,"#bcd3cf",1),(0.78,"#efe3c4",1)]); b+=rect(0,0,w,h,u); k=(h if d else w)/1080
    px,py=(w*0.76,h*0.13) if d else (w*0.62,h*0.13); base=h*0.93 if d else h*0.60; Lw,Rw=(w*0.66,w*0.42) if d else (w*0.95,w*0.75)
    F_=lambda x: py+(base-py)*(min(1,abs((px-46*k if x<px else px+46*k)-x)/(Lw if x<px else Rw))**0.62) if abs(x-px)>46*k else py+math.sin((x-px)/k*0.16)*5*k
    xs=[px-Lw+i*(Lw+Rw)/120 for i in range(121)]; top=[(x,F_(x)) for x in xs]
    rnd=random.Random(5)
    for i in range(9):                                                                                  # flat banded clouds
        y=h*(0.10+0.062*i)*(1 if d else 0.72); x=rnd.uniform(-0.1,0.75)*w; L_=rnd.uniform(0.22,0.5)*w; q=[]; n=7
        for j in range(n+1): q.append((x+L_*j/n,y-rnd.uniform(6,24)*k))
        for j in range(n,-1,-1): q.append((x+L_*j/n+rnd.uniform(-10,10)*k,y+rnd.uniform(4,18)*k))
        b+=path(smooth(q,True,0.9),"#f7f1e1",op=0.86)
    u,dd=lin([(0,"#5b1f1c",1),(0.35,"#9d3b24",1),(0.72,"#c8683a",1),(1,"#52683f",1)]); d_="M"+"L".join(f"{f(x)} {f(y)}" for x,y in top)+f"L{f(xs[-1])} {h+40}L{f(xs[0])} {h+40}Z"; b+=dd+path(d_,u,"#2a1512",2.4*k)
    for i in range(9): a=(i-4)/4; x0=px+a*34*k; x1=px+a*rnd.uniform(90,190)*k; y1=F_(x1)+rnd.uniform(20,90)*k; b+=path(f"M{f(x0-5*k)} {f(py+6*k)}Q{f(lerp(x0,x1,0.4))} {f(lerp(py,y1,0.55))} {f(x1)} {f(y1)}Q{f(lerp(x0,x1,0.6)+5*k)} {f(lerp(py,y1,0.5))} {f(x0+7*k)} {f(py+6*k)}Z","#f7f1e1",op=0.92)
    g0=h*0.90 if d else h*0.585; b+=path(hillpath([(-40,g0),(w*0.2,g0-16*k),(w*0.5,g0+10*k),(w*0.8,g0-8*k),(w+40,g0+6*k)],w,h),"#33502f")
    for i in range(150): x=rnd.uniform(-10,w+10); y=g0+rnd.uniform(-10,26)*k+(i/150)*50*k; z=rnd.uniform(14,30)*k; b+=poly([(x-z*0.4,y),(x+z*0.4,y),(x,y-z*1.5)],rnd.choice(["#24401f","#2e4b2a","#3d5f36"]))
    if not d: b+=rect(0,g0+90*k,w,h,"#2a4326")
    X=px-(300 if d else 250)*k; a=math.degrees(math.atan2(F_(X-12)-F_(X+60*k),60*k+12)); b+=on_slope((X,F_(X)),a,0.98*k,climber(sil("#1d1010"),0.1,39,0.6,rock=("#fff6df","#e3cfa3","#7a5a3a"),edge="#1d1010"))
    return b+circle(w*0.36 if d else w*0.2,h*0.2 if d else h*0.115,56*k,"#d6442c",0.95)
def S_descent(w,h,d):
    u,b=lin([(0,"#5a6fa8",1),(0.35,"#a992bd",1),(0.62,"#f0b79a",1),(0.85,"#fbdc9f",1)]); b+=rect(0,0,w,h,u); k=(h if d else w)/1080; an=17; o=(w*0.715,h*0.66) if d else (w*0.60,h*0.42); P=slope(o[0],o[1],an)
    sx,sy=(w*0.52,h*0.56) if d else (w*0.30,h*0.36); b+=glow(sx,sy,460*k,"#fff1c4",0.9)+circle(sx,sy,74*k,"#fff6da")
    for i,(y,a,col) in enumerate(((0.70,0.13,"#c79ab0"),(0.79,0.11,"#9c7a9f"),(0.89,0.10,"#74608b"))): R=ridge(w,h*(y if d else y*0.66),h*a*(1 if d else 0.6),90+i,13-i*2); b+=path(smooth(R,False,0.9)+f"L{w+60} {h+60}L-60 {h+60}Z",col)
    L=[(-40,P(-(980 if d else 700)*k)[1]+12*k)]+[P(q*k) for q in((-960,-700,-450,-200,0,200,420,700) if d else(-560,-400,-200,0,200,420))]+[(w+60,P(900*k)[1])]; b+=path(hillpath(L,w,h),"#43395f")+path(smooth(L,False,0.9),stroke="#ffdca6",w=3*k,op=0.65)
    q=P(-(640 if d else 500)*k,-43*k); b+=boulder(q[0],q[1],46*k,1,("#ffe3b8","#b58a8e","#4f4168"),20)
    w_={**POSES["walk"],"hip":(0,-50.6),"foot1":(17,5.2),"foot2":(-18,-5.6),"fa1":12,"head":2,"lean":0}; b+=put(o[0],o[1],figure(w_,sil("#2b2344","#8d7097"),cracks=True),3.3*k,True)
    rnd=random.Random(8)
    for i in range(70): x=rnd.uniform(-200,700)*k; p=P(x,rnd.uniform(0,8)*k); z=rnd.uniform(10,26)*k; b+=path(f"M{f(p[0])} {f(p[1])}q{f(-z*0.2)} {f(-z*0.6)} {f(-z*0.5)} {f(-z)}",stroke="#2b2344",w=2.2*k)
    return b
NIGHT=dict(skin="#e9ddc4",line="#132046",cloth="#b8683f",hair="#132046",accent="#d9a441",w=0.6)
def S_orpheus(w,h,d):
    u,b=rad([(0,"#28407a",1),(0.5,"#16264f",1),(1,"#0a1330",1)],0.66 if d else 0.5,0.4 if d else 0.3,0.75); b+=rect(0,0,w,h,u)+stars(w,h,12,170,0.75); k=(h if d else w)/1080; gy=h*0.86 if d else h*0.555; x1,x2=(w*0.565,w*0.80) if d else (w*0.26,w*0.69); s=4.0*k
    b+=path(hillpath([(-40,gy+30*k),(w*0.25,gy+16*k),(w*0.5,gy+2*k),(w*0.7,gy-2*k),(w*0.9,gy),(w+40,gy-16*k)],w,h),"#0a1026")+path(smooth([(-40,gy+30*k),(w*0.25,gy+16*k),(w*0.5,gy+2*k),(w*0.7,gy-2*k),(w*0.9,gy),(w+40,gy-16*k)],False,0.9),stroke="#5c7fc4",w=2.4*k,op=0.6)
    b+=put(x1,gy+2,robed(dict(hip=(0,-52),lean=-2,head=-14,foot1=(8,0),foot2=(-6,0),hand1=(20,-70),hd1=-60,hand2=(24,-66),hd2=-80),st=NIGHT,beard=False,robe="#d9cbb0",over="#b8683f",mantle=True,pattern="plain")+lyre(24,-66,0.95,12,"#d9a441","#132046","#f7edd6"),s)
    b+=put(x2,gy+2,sitter(NIGHT,("#c3cfe8","#6d7fa8","#1f2c55"),4,"#0a1330"),s,True)
    for r_,op in((60,0.7),(110,0.5),(165,0.34),(225,0.22),(290,0.13)): c=(x1+24*s,gy-68*s); b+=path(f"M{f(c[0]+r_*k*1.5*math.cos(-1.05))} {f(c[1]+r_*k*1.5*math.sin(-1.05))}A{f(r_*k*1.5)} {f(r_*k*1.5)} 0 0 1 {f(c[0]+r_*k*1.5*math.cos(-0.1))} {f(c[1]+r_*k*1.5*math.sin(-0.1))}",stroke="#ffe0a0",w=3*k,op=op)
    return b
def S_moon(w,h,d):
    u,b=rad([(0,"#3d5c86",1),(0.4,"#1c3157",1),(1,"#080e22",1)],0.72 if d else 0.55,0.42 if d else 0.3,0.8); b+=rect(0,0,w,h,u)+stars(w,h,21,220,0.9); o,s,L=mount(w,h,d,24); R=52; P=slope(o[0],o[1],24); c=P(s*(R+50),-s*R*0.93); b+=glow(c[0],c[1],s*150,"#fdf3cf",0.55)
    b+=path(hillpath(L,w,h),"#050914")+on_slope(o,24,s,figure(pusher(R+50,R,0.1,0.35),sil("#050914","#33507e")))
    q,dd=rad([(0,"#fffdf2",1),(0.6,"#f6ecc9",1),(1,"#d9caa0",1)],0.4,0.36,0.75); b+=dd+circle(c[0],c[1],R*s,q); rnd=random.Random(4)
    for x,y,r in((-0.35,-0.25,0.2),(0.2,-0.45,0.12),(0.3,0.15,0.24),(-0.2,0.35,0.15),(-0.55,0.2,0.1),(0.6,-0.2,0.09),(0.05,0.0,0.08),(0.1,0.62,0.1)): b+=circle(c[0]+x*R*s,c[1]+y*R*s,r*R*s,"#cdbd92",0.55)+circle(c[0]+(x+0.02)*R*s,c[1]+(y+0.025)*R*s,r*R*s*0.86,"#e6d9b2",0.6)
    return b+path(smooth(L,False,0.9),stroke="#7ea0d4",w=2.4,op=0.55)
SCENES=[("attic-frieze","Black-figure frieze on clay with meander borders",S_attic),("red-figure-tondo","Red-figure cup interior on black gloss",S_tondo),("dawn-ascent","Silhouette climb into a huge rising sun",S_dawn),("constellation","Sisyphus as a constellation over dark hills",S_stars),
("paper-underworld","Layered paper-cut underworld with the Styx",S_paper),("red-wedge","Constructivist circle, wedge and worker",S_wedge),("blueprint","Engineering drawing: net work per cycle, zero",S_blueprint),("red-hill","Very small man on a red mountain, a nod to Hokusai's Red Fuji",S_redhill),
("the-walk-down","Evening walk back down, stone waiting below",S_descent),("orpheus-pause","Orpheus plays and Sisyphus sits on his stone",S_orpheus),("moon-boulder","Pushing the moon up a dark hill",S_moon)]

# =============== POSTERS (1500 x 2100) ===============
PW,PH=1500,2100
def P_once():
    b=clay(PW,PH,9); an=24; o=(330,1500); s=5.2; P=slope(*o,an); L=[(-40,1700)]+[P(u) for u in(-250,0,300,700,1100)]+[(PW+60,P(1400)[1])]
    b+=path(hillpath(L,PW,PH),GLOSS); rnd=random.Random(4)
    for _ in range(80): x=rnd.uniform(0,PW); y=rnd.uniform(1500,1960); k=rnd.uniform(40,90); top=o[1]-(x-o[0])*math.tan(math.radians(an)); b+=path(f"M{f(x)} {f(y)}Q{f(x+k*0.3)} {f(y-k*0.35)} {f(x+k)} {f(y-k*0.08)}",stroke=CLAY,w=3,op=0.8) if y>top+50 and y<1720 else ""
    b+=on_slope(o,an,s,climber(ph=0.1,R=52,strain=0.8,ew=1.1) if False else figure(pusher(102,52,0.1,0.8),BLACK)+boulder(102,-52*0.93,52,1,"limestone",0,edge=GLOSS,ew=1.0))
    b+=rect(0,0,PW,60,GLOSS)+tongues(0,76,PW,110,[GLOSS,RED_])+rect(0,200,PW,12,GLOSS)
    b+=text("ONCE","caps",330,120,540,GLOSS,0.02,"start",860)
    return b+text("MORE","caps",300,PW-110,1960,CLAY,0.04,"end",1200)
HOM=["ἀλλ᾽ ὅτε μέλλοι","ἄκρον ὑπερβαλέειν, τότ᾽ ἀποστρέψασκε κραταιίς:","αὖτις ἔπειτα πέδονδε κυλίνδετο λᾶας ἀναιδής."]
def P_homer():
    u,b=rad([(0,"#2b2019",1),(1,"#0d0906",1)],0.5,0.35,0.8); b+=rect(0,0,PW,PH,u)+rect(60,60,PW-120,PH-120,"none",0,1,f'stroke="{CLAY}" stroke-width="6"')+meander(84,84,PW-168,84,CLAY,16)+meander(84,PH-168,PW-168,84,CLAY,16)
    an=23; o=(870,1090); P=slope(*o,an); a,q=P(-900),P(900); c=uid(); b+=f'<defs><clipPath id="{c}"><rect x="63" y="186" width="{PW-126}" height="1190"/></clipPath></defs><g clip-path="url(#{c})">'+poly([a,q,(q[0],1500),(a[0],1500)],"#2a1810")+path(f"M{f(a[0])} {f(a[1])}L{f(q[0])} {f(q[1])}",stroke=CLAY,w=7)
    k=P(-370,-196); b+=boulder(k[0],k[1],205,1,"terracotta",-60,edge=GLOSS,ew=4)
    for u_,v,l in((-120,-70,150),(-90,-170,190),(-110,-270,150),(-190,-370,120)): x,y=P(u_,v),P(u_+l,v); b+=path(f"M{f(x[0])} {f(x[1])}L{f(y[0])} {f(y[1])}",stroke=CLAY,w=8)
    b+=put(P(350)[0],P(350)[1],figure(dict(hip=(0,-50),lean=-6,head=14,foot1=(12,4.6),foot2=(-11,-1),hand1=(22,-102),hd1=-60,hand2=(12,-108),hd2=-84),RED),5.0,True)+"</g>"+rect(63,1376,PW-126,6,CLAY)
    for i,l in enumerate(HOM): b+=text(l,"greek",60,PW/2,1476+i*80,CLAY,0,"mid",1300)
    for i,l in enumerate(["Just as it is about to tip over the crest,","the weight turns it back, and down to the plain","it rolls again, the shameless stone."]): b+=text(l,"ital",50,PW/2,1752+i*60,CREAM,0,"mid",1300)
    return b
def P_zero():
    b=S_blueprint(1500,2100,False); b+=text("NET WORK","sans",240,750,1560,"#dbe9ff",0.02,"mid",1300)+text("ZERO","sans",350,750,1880,"#ffd37a",0.04,"mid",1300)
    return b+text("What goes up the hill comes back down it. The effort was real; the ledger says otherwise.","mono",26,750,1985,"#dbe9ff",0,"mid",1300)
def P_walk(): return S_descent(1500,2100,False)+text("THE WALK DOWN","caps",150,750,1500,"#ffe6bd",0.03,"mid",1300)+text("IS YOURS","caps",150,750,1680,"#ffe6bd",0.03,"mid",1300)+text("Hands free. Nothing to carry. Look around.","ital",62,750,1830,"#e3cbd6",0,"mid",1250)
def P_again():
    b=rect(0,0,PW,PH,"#efe6d2")+speckle(PW,PH,4,500,["#cbbd9c","#fff8e6"],(0.6,2),(0.2,0.5)); an=27; y=2010
    b+=poly([(0,PH),(PW,PH),(PW,PH-PW*math.tan(math.radians(an))-40),(0,PH-40)],"#141414")
    P=slope(0,PH-40,an); v=0
    for i in range(6): sz=[300,250,206,168,136,110][i]; q=P(150+v*0.51,-(64+v)); b+=g(text("AGAIN","sans",sz,0,0,["#141414","#7c7a74","#d3281e"][i%3],0.02,"start"),f"translate({f(q[0])} {f(q[1])}) rotate({-an})"); v+=sz*0.92
    c=P(1230,-262); return b+circle(c[0],c[1],260,"#d3281e")+circle(c[0],c[1],190,"none",1,'stroke="#efe6d2" stroke-width="4" opacity="0.5"')
def P_visit():
    u,b=lin([(0,"#173f5f",1),(0.45,"#3caea3",1),(0.75,"#f6d55c",1),(1,"#ed8a3c",1)]); b=b+rect(0,0,PW,1500,u); cx,cy=980,560
    b+="".join(poly([(cx,cy),(cx+2200*math.cos(a),cy+2200*math.sin(a)),(cx+2200*math.cos(a+0.09),cy+2200*math.sin(a+0.09))],"#fff3c4",0.16) for a in[i*TAU/34 for i in range(34)])+circle(cx,cy,190,"#fff3c4")
    for i,(y,am,col) in enumerate(((1010,300,"#2a7f86"),(1160,240,"#1f5f73"),(1290,170,"#17475c"))): R=ridge(PW,y,am,120+i,11-i); b+=path("M"+"L".join(f"{f(x)} {f(yy)}" for x,yy in R)+f"L{PW+60} 1700L-60 1700Z",col)
    an=25; o=(520,1210); P=slope(*o,an); L=[(-60,1440)]+[P(u) for u in(-260,0,300,600,900)]+[(PW+60,P(1200)[1])]; b+=path(hillpath(L,PW,1700),"#0e2a3a")+on_slope(o,an,3.5,climber(sil("#0a1f2c","#2c6c7c"),0.1,40,0.6,rock=("#ffe9b0","#e59a4a","#8a3f24"),edge=None))
    b+=rect(0,1500,PW,600,"#f4e9cf")+rect(0,1500,PW,14,"#ed8a3c")+text("VISIT THE HILL","sans",250,750,1760,"#173f5f",0.02,"mid",1330)+text("TARTARUS","caps",92,750,1880,"#c2502a",0.32,"mid",1200)+text("Open daily. Every day. All of them. Return tickets not required.","ital",50,750,1980,"#173f5f",0,"mid",1300)
    return b+rect(26,26,PW-52,PH-52,"none",0,1,'stroke="#f4e9cf" stroke-width="12"')
def P_song(): return S_orpheus(1500,2100,False)+text("FOR ONE SONG","caps",150,750,1530,"#ffe0a0",0.03,"mid",1300)+text("the stone stood still","ital",130,750,1690,"#e9ddc4",0,"mid",1200)+text("Orpheus sang, and Sisyphus sat down on his rock. Ovid, Metamorphoses 10.44","body",44,750,1850,"#8fa6d6",0,"mid",1300)
def P_story():
    W,H=2400,3760; b=rect(0,0,W,H,GLOSS)+text("THE STORY OF SISYPHUS","caps",140,W/2,200,CLAY,0.05,"mid",2200)+meander(60,250,W-120,46,CLAY)
    for i,(n,ti,fn,cap,src) in enumerate(STORY):
        x,y=60+i%3*770,350+i//3*840; b+=f'<svg x="{x}" y="{y}" width="740" height="592" viewBox="40 106 1120 896">{fn()}</svg>'+rect(x,y,740,592,"none",0,1,f'stroke="{CLAY}" stroke-width="4"')
        b+=text(f"{i+1}. {ti}","caps",36,x,y+644,CLAY,0,"start",740); tx,nl=wraptext(cap,"body",27,x,y+682,CREAM,740,1.24,"start"); assert nl<=5,(n,nl); b+=tx
    return b
POSTERS=[("once-more","'Once more', black-figure",P_once,(1500,2100)),("the-shameless-stone","Homer's lines on the falling stone, Greek and English",P_homer,(1500,2100)),("net-work-zero","Blueprint: 'Net work: zero'",P_zero,(1500,2100)),("the-walk-down-is-yours","'The walk down is yours', evening",P_walk,(1500,2100)),
("again","'Again', constructivist type climbing a wedge",P_again,(1500,2100)),("visit-the-hill","Mock travel poster for Tartarus",P_visit,(1500,2100)),("for-one-song","Orpheus stops the stone",P_song,(1500,2100)),("the-story","The whole story in twelve captioned panels",P_story,(2400,3760))]
# =============== PATTERNS (800 x 800, seamless) ===============
def T_meander():
    b=rect(0,0,800,800,CLAY)
    for r_ in range(4): y=r_*200; b+=meander(0,y+18,800,70,GLOSS,8,10)+rect(0,y+4,800,5,GLOSS)+rect(0,y+100,800,5,GLOSS)+"".join(boulder(50+i*100,y+152,30,1+(i+r_*3)%7,"limestone" if (i+r_)%2 else "basalt",i*37,edge=GLOSS,ew=2.6,grain=False) for i in range(8))
    return b
def T_climbers():
    b=rect(0,0,800,800,"#1c2a4a"); C=["#f2b27a","#e9ddc4","#d3573b","#8fb0c9"]
    for r_ in range(4):
        y=(r_+1)*200; x0=-400+(r_%2)*200
        for i in range(4): x=x0+i*400; col=C[(i%2+r_)%4]; b+=poly([(x,y),(x+400,y-150),(x+400,y)],"#2b3d66" if (r_)%2 else "#24345a")+g(climber(sil(col,"#1c2a4a"),0.1 if i%2 else 0.6,36,0.6,rock=("#ffffff","#d6dce8","#8793b0") if col!="#e9ddc4" else ("#f7c79a","#d3573b","#7a2a1a"),edge=None,seed=2),f"translate({x+130} {y-49}) rotate(-20.56) scale(1.02)")
    return b
def T_stones():
    rnd=random.Random(11); b=rect(0,0,800,800,"#ece3d0"); pts=[]
    while len(pts)<34:
        r_=rnd.choice((26,34,44,60)); x,y=rnd.uniform(0,800),rnd.uniform(0,800)
        if all(math.hypot(min(abs(x-a),800-abs(x-a)),min(abs(y-c),800-abs(y-c)))>r_+q+9 for a,c,q in pts): pts.append((x,y,r_))
        elif rnd.random()<0.0004: break
    for i,(x,y,r_) in enumerate(pts): b+="".join(boulder(x+dx,y+dy,r_,1+i%9,["limestone","granite","basalt","marble","terracotta"][i%5],i*53,grain=False) for dx in(-800,0,800) for dy in(-800,0,800) if -r_*1.1<x+dx<800+r_*1.1 and -r_*1.1<y+dy<800+r_*1.1)
    return b
def T_palmette():
    b=rect(0,0,800,800,GLOSS)
    for r_ in range(4): y=r_*200; b+="".join(palmettes(dx+(100 if r_%2 else 0),y+30,800,130,CLAY,"#f1e4cb" if r_%2 else "#a8442a",4) for dx in(-800,0,800) if dx<800 or r_%2==0)+rect(0,y+190,800,5,CLAY)
    return b
def T_blocks():
    b=""; A,B_,C_=("#f0c27b","#c8643c","#6e2b38"); rnd=random.Random(5)
    for r_ in range(-1,11):
        for i in range(-1,9):
            x=i*100+(r_%2)*50; y=r_*80; b+=poly([(x,y),(x+50,y-30),(x+100,y),(x+50,y+30)],A)+poly([(x,y),(x+50,y+30),(x+50,y+80),(x,y+50)],B_)+poly([(x+100,y),(x+50,y+30),(x+50,y+80),(x+100,y+50)],C_)
    for (r_,i) in((1,1),(3,5),(5,2),(7,6),(9,3),(4,0),(8,0)): x=i*100+(r_%2)*50+50; y=r_*80; b+=f'<ellipse cx="{x}" cy="{y+4}" rx="19" ry="9" fill="#6e2b38" opacity="0.35"/>'+boulder(x,y-15,21,1+r_%4,"marble",r_*40,grain=False)
    return b
PATTERNS=[("meander-and-stones","Greek key rows with rolling stones",T_meander),("climbers","Rows of climbers on zigzag hills",T_climbers),("stones","Scattered stones",T_stones),("palmettes","Red-figure palmette bands",T_palmette),("tumbling-blocks","Tumbling-block steps with small boulders",T_blocks)]
# =============== LOOPS: flip-book figures with smooth travel ===============
def flipbook(frames,sched,n,dur):
    """frames: SVG strings; sched: frame index for each of n equal ticks."""
    out=""
    for k,fr in enumerate(frames):
        on=[1 if sched[i]==k else 0 for i in range(n)]; ts=[(0,on[0])]+[(i/n,on[i]) for i in range(1,n) if on[i]!=on[i-1]]
        out+=f'<g visibility="{"visible" if on[0] else "hidden"}"><animate attributeName="visibility" calcMode="discrete" dur="{dur}s" repeatCount="indefinite" values="{";".join("visible" if v else "hidden" for _,v in ts)}" keyTimes="{";".join(f"{q:.5f}".rstrip("0").rstrip(".") or "0" for q,_ in ts)}"/>{fr}</g>'
    return out
def track(kind,keys,dur,extra=""):
    """keys: [(time, value string)]"""
    return f'<animateTransform attributeName="transform" type="{kind}" dur="{dur}s" repeatCount="indefinite" values="{";".join(v for _,v in keys)}" keyTimes="{";".join(f"{q/dur:.5f}" for q,_ in keys)}" {extra}/>'
def walkpose(ph,an,stride=STRIDE):
    tn=math.tan(math.radians(an)); half=stride*0.31; F=[]
    for q in(ph%1,(ph+0.5)%1):
        if q<0.62: s=q/0.62; x=lerp(half,-half,s); fa=max(0,(s-0.6)/0.4)*30 if s>0.6 else lerp(-8,0,min(1,s*5)); F.append(((x,x*tn),fa))
        else: s=(q-0.62)/0.38; e=s*s*(3-2*s); x=lerp(-half,half,e); F.append(((x,x*tn-8*math.sin(math.pi*s)),lerp(30,-8,min(1,s*1.4))))
    sw=22*math.cos(ph*TAU); return dict(hip=(0,-48.6+1.2*math.cos(ph*2*TAU)),lean=1,head=8,a1=(-sw-2,14),a2=(sw-2,14),foot1=F[0][0],foot2=F[1][0],fa1=F[0][1],fa2=F[1][1])
def labour(o,an,s,R,st,stone,strides=5):
    """One whole round: climb, slip, fall, walk down. 16 s, 200 ticks. stone(x) -> svg of the stone centred on 0,0 (unrotated parts, rotated parts)."""
    T,N=16,200; P=slope(*o,an); D=STRIDE*s*strides; bx=R+50; fr=[]; sched=[]
    for i in range(20): fr.append(on_slope((0,0),an,s,figure(pusher(bx,R,i/20,0.55),st)))
    for i in range(12): fr.append(g(figure(walkpose(i/12,an),st),f"scale({f2(-s)} {f2(s)})"))
    ex=[on_slope((0,0),an,s,figure({**pusher(bx,R,0.1,1.0),"head":-44},st)),on_slope((0,0),an,s,figure(dict(hip=(0,-44),lean=30,head=-20,hand1=(30,-76),hd1=-50,hand2=(24,-88),hd2=-60,foot1=(10,0),foot2=(-24,0),fa2=22),st))]
    dn=lambda q: g(figure(q,st),f"scale({f2(-s)} {f2(s)})"); tn=math.tan(math.radians(an))
    ex+=[dn(dict(hip=(0,-49),lean=-10,head=8,hand1=(24,-92),hd1=-40,hand2=(14,-104),hd2=-70,foot1=(12,12*tn),foot2=(-12,-12*tn))),dn(dict(hip=(0,-49),lean=-2,head=16,a1=(6,16),a2=(14,20),foot1=(11,11*tn),foot2=(-11,-11*tn))),on_slope((0,0),an,s,figure(dict(hip=(2,-46),lean=26,head=-12,hand1=(28,-62),hand2=(28,-72),foot1=(9,0),foot2=(-20,0),fa2=18),st))]
    fr+=ex; sched=[i%20 for i in range(100)]+[32]*5+[0]*3+[32]*4+[33]*3+[34]*13+[35]*8; k=len(sched); sched+=[20+(i%12) for i in range(60)]+[36]*(200-k-60); assert len(sched)==N,(len(sched))
    tk=T/N; tw=k*tk; at=lambda u,v=0: "{:.1f} {:.1f}".format(*P(u,v))
    man=flipbook(fr,sched,N,T); man=f'<g>{track("translate",[(0,at(0)),(8,at(D)),(tw,at(D)),(tw+60*tk,at(0)),(T,at(0))],T)}{man}</g>'
    cu=lambda u: at(bx*s+u,-R*s*0.93); t0,t1=9.0,11.4; keys=[(0,0),(8,D),(8.5,D+16),(t0,D+2)]+[(lerp(t0,t1,q),D*(1-q*q)) for q in[i/10 for i in range(1,11)]]+[(t1+0.16,20),(t1+0.36,0),(T,0)]
    keys[3]=(t0,D); body,turn=stone(R*s); ang=lambda u: math.degrees(u/(R*s))
    return man,f'<g>{track("translate",[(q,cu(u)) for q,u in keys],T)}{turning(turn,[(q,ang(u)) for q,u in keys],T)}{body}</g>',D,T,keys
def shade(R): u,d=rad([(0,"#ffffff",0.22),(0.45,"#ffffff",0),(0.7,"#000000",0.08),(1,"#000000",0.42)],0.36,0.32,0.72); return d+circle(0,0,R*1.08,u)
def rollstone(seed,rock,edge=None,ew=3,n=40):
    """A stone in two parts: what turns, and its light and shade, which are clipped to the turning outline but do not turn themselves ({BACK} becomes the counter-rotation)."""
    def make(R): c=uid(); return "",boulder(0,0,R*1.0,seed,rock,0,light=(-0.05,-0.1,1),edge=edge,ew=ew,n=n)+f'<defs><clipPath id="{c}">{path("M"+"L".join(f"{f2(x)} {f2(y)}" for x,y in outline(0,0,R,seed,0,n))+"Z","#000000")}</clipPath></defs><g clip-path="url(#{c})"><g>{{BACK}}{shade(R)}</g></g>'
    return make
def turning(svg_,keys,dur):
    """Rotate svg_ by keys [(time, degrees)]; anything marked {BACK} is held still."""
    return f'<g>{track("rotate",[(q,f"{a:.1f}") for q,a in keys],dur)}{svg_.replace("{BACK}",track("rotate",[(q,f"{-a:.1f}") for q,a in keys],dur))}</g>'
def L_labour():
    w,h=1920,1080; an=20; o=(330,900); s=2.9; e=h*0.075; b=clay(w,h,3); P=slope(*o,an); man,st,D,T,_=labour(o,an,s,39,BLACK,rollstone(1,"limestone",GLOSS,4))
    arc=[(i/40*T,"{:.0f} {:.0f}".format(lerp(120,w+260,i/40) if i<=40 else 0,860-600*math.sin(math.pi*min(1,i/40*1.02+0.02)))) for i in range(41)]
    sun=circle(0,0,62,GOLD,1,f'stroke="{GLOSS}" stroke-width="5"')+"".join(path(f"M{f(math.cos(a)*76)} {f(math.sin(a)*76)}L{f(math.cos(a)*(98 if i%2 else 110))} {f(math.sin(a)*(98 if i%2 else 110))}",stroke=GLOSS,w=6) for i,a in enumerate([k*TAU/16 for k in range(16)]))
    b+=f'<g>{track("translate",arc,T)}{sun}</g>'; L=[(-40,o[1]+42),(120,o[1]+34)]+[P(u) for u in(-110,0,300,700,1100,1500)]+[P(1640,4),(w+60,P(1640)[1]+60)]
    b+=path(hillpath(L,w,h),GLOSS); rnd=random.Random(6)
    for _ in range(110):
        x=rnd.uniform(0,w); y=rnd.uniform(420,960); k=rnd.uniform(30,80); top=o[1]-(x-o[0])*math.tan(math.radians(an))
        if y>top+40: b+=path(f"M{f(x)} {f(y)}Q{f(x+k*0.3)} {f(y-k*0.35)} {f(x+k)} {f(y-k*0.08)}",stroke=CLAY,w=2.6,op=0.85)
    b+=man+st+rect(0,0,w,e*0.22,GLOSS)+rect(0,e*0.22,w,e*0.9,CLAY)+tongues(0,e*0.3,w,e*0.62,[GLOSS,RED_])+rect(0,e*0.98,w,e*0.1,GLOSS)
    return b+rect(0,h-e*1.5,w,e*1.5,CLAY)+rect(0,h-e*1.5,w,e*0.1,GLOSS)+meander(e*0.2,h-e*1.25,w-e*0.4,e*0.82,GLOSS)+rect(0,h-e*0.24,w,e*0.24,GLOSS)
def fade(vals,T): return f'<animate attributeName="opacity" dur="{T}s" repeatCount="indefinite" values="{";".join(str(v) for _,v in vals)}" keyTimes="{";".join(f"{q/T:.4f}" for q,_ in vals)}"/>'
def L_day():
    w,h=1920,1080; an=22; o=(300,910); s=2.8; P=slope(*o,an); T=16; b=rect(0,0,w,h,"#0a1230")
    sky=[([(0,"#0a1230",1),(0.6,"#1a2a58",1),(1,"#31477c",1)],None),([(0,"#2b2f63",1),(0.5,"#b4566f",1),(0.8,"#f7a362",1),(1,"#ffd38c",1)],[(0,1),(3,1),(5,0),(9.4,0),(10.6,1),(12,0.7),(13.2,0),(15,0),(T,1)]),([(0,"#2f7fb8",1),(0.6,"#8cc6dd",1),(1,"#f4e6bd",1)],[(0,0),(2.4,0),(5.4,1),(9.4,1),(11,0),(T,0)])]
    for S_,v in sky: u,d=lin(S_); b+=(d+rect(0,0,w,h,u)) if v is None else f'<g opacity="{v[0][1]}">{fade(v,T)}{d}{rect(0,0,w,h,u)}</g>'
    b=b.replace('<g opacity="1">','<g opacity="1">',1); st_=stars(w,h,14,200,0.75); b+=f'<g opacity="0">{fade([(0,0),(11.6,0),(13,1),(14.8,1),(T,0)],T)}{st_}</g>'
    def sun(R): q,d=rad([(0,"#fffbe6",1),(0.7,"#ffe08a",1),(1,"#ffb84d",1)]); return d+glow(0,0,R*3.4,"#ffd98a",0.75)+circle(0,0,R,q),""
    man,stone,D,_,keys=labour(o,an,s,42,sil("#0d1124","#3c4a78"),sun)
    for i,(y,a,col) in enumerate(((0.72,0.22,"#4b5a8a"),(0.84,0.18,"#2f3a66"))): R=ridge(w,h*y,h*a,60+i,13-i*2); b+=path("M"+"L".join(f"{f(x)} {f(yy)}" for x,yy in R)+f"L{w+60} {h+60}L-60 {h+60}Z",col,op=0.75)
    L=[(-40,o[1]+44),(100,o[1]+36)]+[P(u) for u in(-110,0,300,700,1100,1500)]+[P(1620,4),(w+60,P(1620)[1]+70)]
    return b+stone+path(hillpath(L,w,h),"#0d1124")+path(smooth(L,False,0.9),stroke="#ffcf8a",w=2.4,op=0.45)+man
def L_endless():
    w,h=1920,1080; an=20; T=16; s=3.3; o=(1010,840); R=STRIDE*8/(2*TAU); P=slope(*o,an); go=STRIDE*8*s
    u,b=lin([(0,"#1c2140",1),(0.34,"#5a3a68",1),(0.6,"#d6636a",1),(0.8,"#f7a65c",1),(1,"#ffd98f",1)]); b+=rect(0,0,w,h,u)+glow(1330,520,620,"#ffe3a0",0.8)+circle(1330,520,210,"#fff0c2",0.95)
    for i,(y,am,col,per) in enumerate(((700,190,"#c9606f",480),(800,170,"#93466a",640),(900,140,"#5d305a",960))):
        rnd=random.Random(50+i); n=6; q=[(per*k/n,y-am*rnd.uniform(0.2,1)*(1 if k%2 else 0.4)) for k in range(n)]; pts=[(x+per*m,yy) for m in range(-1,int(w/per)+3) for x,yy in q]; b+=f'<g>{track("translate",[(0,"0 0"),(T,f"{-per} 0")],T)}{path("M"+"L".join(f"{f(x)} {f(yy)}" for x,yy in pts)+f"L{f(pts[-1][0])} {h+60}L{f(pts[0][0])} {h+60}Z",col,op=0.94)}</g>'
    A,B_=P(-1600),P(1500); b+=poly([A,B_,(B_[0],h+900),(A[0],h+900)],"#24142c"); rnd=random.Random(3); tile=""
    for i in range(40): x=rnd.uniform(0,go); z=rnd.uniform(10,34); k=rnd.random(); tile+=path(f"M{f(x)} 2q{f(-z*0.2)} {f(-z*0.6)} {f(-z*0.6)} {f(-z)}M{f(x+5)} 2q{f(z*0.1)} {f(-z*0.5)} {f(z*0.3)} {f(-z*0.8)}",stroke="#24142c",w=3) if k<0.6 else path(f"M{f(x)} {f(rnd.uniform(40,300))}q{f(z)} {f(-z*0.6)} {f(z*2.6)} {f(-z*0.1)}",stroke="#6b3f5c",w=3)
    for x,hh in((go*0.2,150),(go*0.72,110)): tile+=g(rect(-22,-hh,44,hh+40,"#24142c")+rect(-30,-hh-12,60,14,"#24142c")+poly([(-22,-hh-12),(-10,-hh-34),(4,-hh-20),(18,-hh-12)],"#24142c"),f"translate({f(x)} 0) rotate({an})")                # broken columns drift past
    b+=on_slope(o,an,1,f'<g>{track("translate",[(0,"0 0"),(T,f"{-go:.1f} 0")],T)}{"".join(g(tile,f"translate({f(go*m)} 0)") for m in(-1,0,1))}</g>')
    N=160; fr=[figure(pusher(R+50,R,i/20,0.55),sil("#1a0e22","#7b3f56")) for i in range(20)]; body,turn=rollstone(1,("#b06a72","#5b3350","#2a1530"))(R*s)
    return b+on_slope(o,an,s,flipbook(fr,[i%20 for i in range(N)],N,T))+f'<g transform="translate({f(P((R+50)*s,-R*s*0.93)[0])} {f(P((R+50)*s,-R*s*0.93)[1])})">{turning(turn,[(0,0),(T,720)],T)}{body}</g>'
def L_planet():
    w=800; T=8; s=1.55; cx,cy=400,520; Rp=3*STRIDE*4/TAU; R=STRIDE*4/TAU; q=Rp+R*0.95; dl=math.asin((R+40)/q); c=(q*math.sin(dl),Rp-q*math.cos(dl)); tilt=-21; N=80
    def pose(ph): p=pusher(c[0],R,ph,0.35,38); hd=lambda a:(c[0]+R*0.9*math.cos(math.radians(a)),c[1]+R*0.9*math.sin(math.radians(a))); p.update(hand1=hd(198),hand2=hd(222),hd1=-70,hd2=-46); curve=lambda pt:(pt[0],pt[1]+Rp-math.sqrt(max(0,Rp*Rp-pt[0]*pt[0]))); p["foot1"],p["foot2"]=curve(p["foot1"]),curve(p["foot2"]); return p
    third=column(0,2,34,9,"#8a5a3c","#8a5a3c","#c98d5c")+"".join(path(f"M{x} 2q-2 -7 -5 -10M{x} 2q1 -7 4 -9",stroke="#5d7a3c",w=1.6) for x in(16,24,-14))
    deco="".join(g(third if j==0 else (path("M0 3V-14",stroke="#6b4a2c",w=2.4)+circle(0,-22,11,"#6f8f46")+circle(-7,-16,8,"#5d7a3c")+circle(7,-17,8,"#7fa050") if j==1 else rosette(0,-7,5,"#c0502e",6)+path("M0 3V-4",stroke="#5d7a3c",w=1.4)),f"rotate({i*120+j*40}) translate(0 {f2(-Rp)})") for i in range(3) for j in range(3))
    marks="".join(path(f"M{f2(rr*math.cos(a))} {f2(rr*math.sin(a))}A{rr} {rr} 0 0 1 {f2(rr*math.cos(a+d))} {f2(rr*math.sin(a+d))}",stroke="#a05a30",w=1.6) for i in range(3) for rr,a0,d in((Rp*0.86,0.2,0.24),(Rp*0.74,0.9,0.3),(Rp*0.6,1.5,0.34),(Rp*0.88,1.6,0.16),(Rp*0.42,0.5,0.5)) for a in(a0+i*TAU/3,))
    u,d=rad([(0,"#efb07a",1),(0.7,"#d9824a",1),(1,"#b0612f",1)],0.38,0.32,0.8)
    planet=d+f'<g>{track("rotate",[(0,"0"),(T,"-120")],T)}{deco}</g>'+circle(0,0,Rp,u,1,f'stroke="{GLOSS}" stroke-width="1.6"')+f'<g>{track("rotate",[(0,"0"),(T,"-120")],T)}{marks}</g>'
    body,turn=rollstone(1,"limestone",GLOSS,1.1)(R); fr=[figure(pose(i/20),BLACK) for i in range(20)]
    man=flipbook(fr,[i%20 for i in range(N)],N,T)+f'<g transform="translate({f2(c[0])} {f2(c[1])})">{turning(turn,[(0,0),(T,360)],T)}{body}</g>'
    return g(planet+g(g(man,f"translate(0 {f2(-Rp)})"),f"rotate({tilt})"),f"translate({cx} {cy}) scale({s})")
LOOPS=[("the-whole-labour","Climb, slip, fall and the walk back down, while the sun crosses the frieze",L_labour,(1920,1080)),("sun-stone","The stone is the sun: he rolls the day up, it falls, he walks home under stars",L_day,(1920,1080)),
("endless-slope","A climb that never arrives, at sunrise",L_endless,(1920,1080)),("little-planet","Loading animation: a very small world and a stone (transparent)",L_planet,(800,800))]
# =============== the base picture for the filter series ===============
DAY=dict(skin="#c98a5c",line="#3a2016",cloth="#b8322a",hair="#2a1a14",accent="#e8c15a",w=0.7)
def base_picture():
    w=1200; an=22; o=(330,930); s=5.4; P=slope(*o,an); u,b=lin([(0,"#2f6f9f",1),(0.45,"#8fbfc9",1),(0.72,"#f3e0ae",1),(1,"#f2c27a",1)]); b+=rect(0,0,w,w,u)+glow(270,330,430,"#fff3c8",0.9)+circle(270,330,104,"#fff6d8")
    for i,(y,a,col,d_) in enumerate(((800,300,"#7fa0b4","#5f8299"),(880,230,"#567a80","#3f6067"))):
        R=ridge(w,y,a,130+i*3,9-i); b+=path("M"+"L".join(f"{f(x)} {f(yy)}" for x,yy in R)+f"L{w+60} {w+60}L-60 {w+60}Z",col)+"".join(path(f"M{f(R[k][0])} {f(R[k][1])}L{f(R[k+1][0])} {f(R[k+1][1])}L{f(R[k][0]+20)} {f(w)}Z",d_,op=0.7) for k in range(1,len(R)-1,2))
    L=[(-40,1090)]+[P(q) for q in(-250,0,300,600,900)]+[(w+60,P(1100)[1])]; u,d=lin([(0,"#c79a52",1),(0.5,"#8a6a3a",1),(1,"#4a3a26",1)]); b+=d+path(hillpath(L,w,w),u); rnd=random.Random(6)
    for _ in range(110):
        x=rnd.uniform(0,w); y=rnd.uniform(560,1190); k=rnd.uniform(40,120); top=o[1]-(x-o[0])*math.tan(math.radians(an))
        if y>top+36: b+=path(f"M{f(x)} {f(y)}Q{f(x+k*0.4)} {f(y-k*0.4)} {f(x+k)} {f(y-k*0.1)}Q{f(x+k*0.4)} {f(y-k*0.16)} {f(x)} {f(y)}Z",rnd.choice(["#5d4527","#dcb46c","#6f7a3c"]),op=0.75)
    c=P(s*102,-s*52*0.93); return b+on_slope(o,an,s,figure(pusher(102,52,0.1,0.8),DAY))+boulder(c[0],c[1],52*s,1,"limestone",0,edge="#4a3a2a",ew=3)+on_slope(o,an,s,"")
# =============== output ===============
RE,HE,AR,WI="resilience-and-endurance","heritage-and-tradition","creativity-and-arts","wisdom-and-learning"
def build(only=()):
    index=json.load(open(OUT+"/kit.json")) if only and os.path.exists(OUT+"/kit.json") else []; index=[r for r in index if r["type"] not in only]
    for t_ in (only or ("story","elements","scenes","posters","patterns","loops")): shutil.rmtree(f"{OUT}/{t_}",ignore_errors=True)
    def write(sub_,name,w,h,fn,desc,use,values,form="",**kw):
        if only and sub_ not in only: return
        os.makedirs(f"{OUT}/{sub_}",exist_ok=True); reset(); fname=f"{name}{'--'+form if form else ''}.svg"; open(f"{OUT}/{sub_}/{fname}","w",encoding="utf-8").write(svg(w,h,fn()))
        index.append(dict(file=f"{sub_}/{fname}",name=name,type=sub_,form=form or sub_,width=w,height=h,description=desc,culture_values=values,suggested_use=use,origin="original artwork generated by tools/sisyphus_kit.py",**kw))
    for n,ti,fn,cap,src in STORY: write("story",n,1200,1200,fn,ti,"story slides, comics, onboarding, teaching",[HE,WI],text=cap,ancient_source=src)
    for n,d,fn in ELEMENTS: write("elements",n,1000,1000,fn,d,"transparent layer for scenes, stickers and animation",[AR,HE])
    for n,d,fn in SCENES:
        write("scenes",n,1920,1080,lambda: fn(1920,1080,True),d,"login or title background: art right, form left",[RE,AR],"desktop"); write("scenes",n,1080,1920,lambda: fn(1080,1920,False),d,"mobile splash: art top, form bottom",[RE,AR],"mobile")
    for n,d,fn,(w,h) in POSTERS: write("posters",n,w,h,fn,d,"poster, cover or slide",[RE,AR])
    for n,d,fn in PATTERNS: write("patterns",n,800,800,fn,d,"seamless tile for backgrounds and print",[AR,HE])
    for n,d,fn,(w,h) in LOOPS: write("loops",n,w,h,fn,d,"loading animation" if w==800 else "animated background",[RE])
    order=["story","elements","scenes","posters","patterns","loops"]; index.sort(key=lambda r: order.index(r["type"])); json.dump(index,open(OUT+"/kit.json","w"),indent=1,ensure_ascii=False); print(len(index),dict(collections.Counter(r["type"] for r in index)))
if __name__=="__main__":
    if sys.argv[2:3]==["base"]: reset(); print(svg(1200,1200,base_picture()))                          # used by tools/sisyphus_series.mjs
    else: build(tuple(sys.argv[2:]))
