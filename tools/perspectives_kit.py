"""Original artwork for the perspectives collection: how management, economics and psychology have looked at people at work.
usage: perspectives_kit.py fontcache [type ...]   -> assets/perspectives_kit/{chapters,cards,elements,scenes,posters,patterns,loops}/*.svg + kit.json
Then: KIT=perspectives_kit node tools/sisyphus_render.js   (WebP exports). Fonts (OFL / Apache 2.0) are converted to outlines, so the SVGs need none."""
import collections, json, os, shutil, sys
from perspectives_art import *
import perspectives_art as PA, detective_art as DA
from detective_kit import em, fig, sky, fogbank, stars, rain, hills, moon, skyline, terrace, bookcase
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),".."); OUT=ROOT+"/assets/perspectives_kit"
W0,H0=1080,800                                                                                                  # picture area of a chapter
def floor(y,w,h,c,n=7,vx=None):
    """Boards in one-point perspective."""
    vx=w/2 if vx is None else vx; return rect(0,y,w,h-y,c)+"".join(seg(vx+(i-9)*w*0.045,y,vx+(i-9)*w*0.19,h,2.4,INK,0.32) for i in range(19))+seg(0,y,w,y,6)
def window(x,y,w,h,glass,cols=3,rows=4,arch=False,fr="#efe6cf"):
    d=f"M{f(x)} {f(y+h)}V{f(y+w*0.18)}Q{f(x+w/2)} {f(y-w*0.18)} {f(x+w)} {f(y+w*0.18)}V{f(y+h)}Z" if arch else rr(x,y,w,h,2)
    return shp(d,glass,14,fr)+clip(d,"".join(seg(x+w*i/cols,y-w*0.2,x+w*i/cols,y+h,6,fr) for i in range(1,cols))+"".join(seg(x,y+h*j/rows,x+w,y+h*j/rows,6,fr) for j in range(1,rows))+poly([(x+w*0.1,y+h),(x+w*0.55,y-20),(x+w*0.75,y-20),(x+w*0.3,y+h)],"#ffffff",0.16))+line(d,3.5)
def shaft(x1,y1,x2,y2,w1,w2,col="#fff0bf",op=0.34): u,d=lin([(0,col,op),(1,col,0)]); return d+poly([(x1,y1),(x1+w1,y1),(x2+w2,y2),(x2,y2)],u)
def table(x,y,w,h,c=WOOD,t=20,legs=2): return "".join(shp(rr(x+w*(0.04+i*0.86/(legs-1)),y+t,w*0.06,h-t,3),mix(c,"#000000",0.22),5) for i in range(legs))+shp(rr(x,y,w,t,4),c,6)+line(f"M{f(x+10)} {f(y+t*0.55)}H{f(x+w-14)}",2,INK,0.35)
def sign(x,y,s,w,c,fg=CREAM,h=54,size=34): return shp(rr(x-w/2,y,w,h,6),c,5)+text(s,"fell",size,x,y+h*0.68,fg,0.04,maxw=w-26)
# =============== THE THREE THREADS ===============
YS=(908,930,952)                                                                                                 # same heights at both edges of every plate, so plates join into one frieze
def bead(x,y,k,r=15): return circle(x,y,r+3,INK)+circle(x,y,r,STRAND[k])+text(k[0].upper(),"fell",r*1.5,x,y+r*0.5,CREAM)
def threads(kind,w=1200,ys=YS,lw=11):
    M,E,P=ys; K={}
    if kind=="flat": K=dict(m=[(0,M),(w,M)],e=[(0,E),(w,E)],p=[(0,P),(w,P)])
    elif kind=="mp": K=dict(m=[(0,M),(330,M),(480,P),(620,M),(760,P),(900,M),(w,M)],e=[(0,E),(w,E)],p=[(0,P),(330,P),(480,M),(620,P),(760,M),(900,P),(w,P)])                     # management and psychology
    elif kind=="me": K=dict(m=[(0,M),(360,M),(500,E),(640,M),(780,E),(900,M),(w,M)],e=[(0,E),(360,E),(500,M),(640,E),(780,M),(900,E),(w,E)],p=[(0,P),(w,P)])                      # management and economics
    elif kind=="ep": K=dict(m=[(0,M),(w,M)],e=[(0,E),(360,E),(500,P),(640,E),(780,P),(900,E),(w,E)],p=[(0,P),(360,P),(500,E),(640,P),(780,E),(900,P),(w,P)])                      # economics and psychology
    elif kind=="all": K=dict(m=[(0,M),(230,M),(380,P),(530,E),(680,M),(830,P),(980,M),(w,M)],e=[(0,E),(230,E),(380,M),(530,P),(680,E),(830,M),(980,E),(w,E)],p=[(0,P),(230,P),(380,E),(530,M),(680,P),(830,E),(980,P),(w,P)])
    elif kind=="apart": K=dict(m=[(0,M),(300,M),(600,M-16),(900,M),(w,M)],e=[(0,E),(w,E)],p=[(0,P),(300,P),(600,P+16),(900,P),(w,P)])
    def dd(P):
        o=f"M{f(P[0][0])} {f(P[0][1])}"
        for (a,b),(c,d) in zip(P,P[1:]): m=(a+c)/2; o+=f"C{f(m)} {f(b)} {f(m)} {f(d)} {f(c)} {f(d)}"
        return o
    o=""
    L=[("m",MGT),("e",ECO),("p",PSY)]; n=max(len(v) for v in K.values())
    for j,(k,c) in enumerate(L): o+=path(dd(K[k]),"none",INK,lw+5).replace('stroke-linecap="round"','stroke-linecap="butt"')+path(dd(K[k]),"none",c,lw).replace('stroke-linecap="round"','stroke-linecap="butt"')+path(dd([(a,b-lw*0.22) for a,b in K[k]]),"none","#ffffff",2.2,0.35)
    return o
ROMAN=["I","II","III","IV","V","VI","VII","VIII","IX","X","XI","XII"]
def chapter(n,title,years,seen,ask,kind,body,ac=BLOOD):
    b=rect(0,0,1200,1200,PAPER)+speckle(1200,1200,n*7,160,["#8a6b3c","#5d4527"],(0.8,2.6),(0.06,0.24))+line("M0 24H1200M0 1176H1200",5)+line("M0 36H1200M0 1164H1200",2)+line("M24 24V880M24 980V1176M1176 24V880M1176 980V1176",5)+line("M36 36V880M36 980V1164M1164 36V880M1164 980V1164",2)
    b+=g(clip(f"M0 0H{W0}V{H0}H0Z",body),"translate(60 60)")+line(f"M60 60H{60+W0}V{60+H0}H60Z",6)+threads(kind)+"".join(bead(92,y,k,10) for y,k in zip(YS,("management","economics","psychology")))
    b+=text(title,"fell",72,600,1046,INK,maxw=860)+text(years,"fellr",34,600,1096,ac,0.06)+text(seen,"felli",36,600,1144,INK,0.01,maxw=960)+circle(112,1044,38,ac)+text(ROMAN[n-1],"fell",38,112,1057,PAPER,maxw=58)
    return b+g(HEADS[n-1][2](),"translate(1046 992) scale(0.104)")
# --------------- I. The steward
def aloom(x,y,s): return g(shp("M-90 0V-250H-74V0ZM74 0V-250H90V0Z",WOOD,5)+shp(rr(-104,-262,208,18,4),WOOD,5)+rect(-66,-240,132,90,"#b9492f")+"".join(rect(-66,-226+i*26,132,8,"#edc98a") for i in range(3))+line("".join(f"M{-60+i*13} -240V-46" for i in range(10)),2,INK,0.7)+"".join(dot(-60+i*13,-40,6,CLAY,2.5) for i in range(10)),f"translate({x} {y}) scale({s})")
def olive(x,y,s,seed=3):
    r=random.Random(seed); return g(shp("M-26 0C-10 -60 -40 -110 -8 -170C-30 -200 -60 -220 -80 -250L-60 -260C-30 -230 -6 -220 6 -200C20 -230 50 -250 70 -290L88 -280C70 -230 40 -190 30 -160C16 -110 40 -50 34 0Z","#7a6a52",6)+"".join(ellipse(r.gauss(0,80),-290+r.gauss(0,46),r.uniform(36,64),r.uniform(24,40),r.choice(["#7f8f5c","#6d7f4a","#93a06b"])) for _ in range(26)),f"translate({x} {y}) scale({s})")
def ellipse(x,y,a,b,c,op=1): return f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(a)}" ry="{f(b)}" fill="{c}" opacity="{op}"/>'
def column(x,y0,y1,w,c="#eadfc4"): return shp(rr(x-w*0.72,y0,w*1.44,w*0.3,3),c,5)+shp(f"M{f(x-w*0.55)} {f(y0+w*0.3)}H{f(x+w*0.55)}L{f(x+w*0.42)} {f(y0+w*0.62)}H{f(x-w*0.42)}Z",c,5)+shp(f"M{f(x-w*0.4)} {f(y0+w*0.62)}H{f(x+w*0.4)}L{f(x+w*0.5)} {f(y1-w*0.2)}H{f(x-w*0.5)}Z",c,5)+"".join(line(f"M{f(x+w*k*0.4)} {f(y0+w*0.7)}L{f(x+w*k*0.5)} {f(y1-w*0.26)}",2.6,INK,0.45) for k in(-0.6,-0.2,0.2,0.6))+shp(rr(x-w*0.7,y1-w*0.2,w*1.4,w*0.2,3),c,5)
def c_steward():
    b=sky(W0,560,[(0,"#8fb9c4",1),(1,"#f3e2b6",1)])+path(hills(W0,430,26,5),"#c3b27d",INK,4)+path(hills(W0,480,18,9),"#a9a066",INK,4)+olive(610,560,0.72)+olive(480,552,0.46,8)
    b+=rect(0,560,W0,240,"#d9bd86")+seg(0,560,W0,560,5)+"".join(line(f"M{540+(i-6)*60} 560L{540+(i-6)*190} 800",2.4,INK,0.28) for i in range(13))+"".join(seg(0,y,W0,y,2.4,INK,0.28) for y in(596,650,726))
    b+=rect(0,0,330,620,"#c98f5e")+hat("M0 0H330V620H0Z",60,17,3,INK,0.18)+seg(330,60,330,620,6)
    for j,(y,s,n) in enumerate(((176,0.374,7),(306,0.432,6),(452,0.533,5),(616,0.648,4))): b+=shp(rr(-10,y,336,16,2),WOOD,5)+"".join(g(amphora(0,-118,1,[CLAY,"#e3b06a","#b5562f","#d9895a"][j]),f"translate({f(36+i*(262/(n-1)))} {y}) scale({s})") for i in range(n))
    b+=aloom(880,600,1.16)
    b+=pers(846,716,300,top="#e9dfc8",body="robe",style="bun",hair_="#4a2f1e",arms=((( -14,-62),(-6,-50)),((14,-66),(24,-72))),collar=None)
    b+=pers(530,752,342,flip=True,top=MGT,body="robe",hair_="#3a2a20",style="curly",arms=(((-12,-60),(8,-56)),((14,-62),(22,-60))),hat_=None)+g(shp(rr(-40,-52,80,104,6),WOOD,5)+rect(-30,-42,60,84,"#2a1f18")+"".join(line(f"M-22 {-30+i*15}H{(18,10,20,6,14)[i]}",3,"#e8d6a8") for i in range(5)),"translate(450 548) rotate(-12)")
    b+=pers(676,734,316,top="#5d7f86",body="robe",skin="#8a5a3c",hair_="#17110f",style="curly",arms=(((-12,-60),(6,-48)),((13,-60),(14,-46))))+g(amphora(0,-118,1,"#e3b06a"),"translate(726 640) scale(0.42)")
    b+=column(364,40,664,74)+column(1046,40,690,78)+shp(rr(-20,-20,1120,74,2),"#e2d3b0",6)+"".join(poly([(x,22),(x+26,22),(x+26,42),(x+12,42),(x+12,34),(x+4,34)],MGT,0.75) for x in range(6,1080,44))+line("M0 14H1080",3,INK,0.6)
    return b+shaft(420,60,250,800,560,900,"#fff2c4",0.25)
# --------------- II. The trader with a conscience
def loaf(x,y,s,c="#c98a3f"): return g(shp("M-40 0C-52 -34 -24 -46 0 -46C24 -46 52 -34 40 0Z",c,5)+line("M-18 -36L-8 -14M2 -40L12 -16M22 -34L28 -16",4,"#7a4a1a"),f"translate({f(x)} {f(y)}) scale({f2(s)})")
def ham(x,y,s): return g(line("M0 -60V-30",4)+shp("M-6 -34C-30 -20 -40 20 -20 46C0 66 30 50 30 20C30 -6 14 -24 8 -34Z","#b5483a",5)+circle(4,24,10,"#efc7b0"),f"translate({f(x)} {f(y)}) scale({f2(s)})")
def barrel(x,y,s,c=WOOD): return g(shp("M-40 0C-54 -36 -54 -70 -40 -104H40C54 -70 54 -36 40 0Z",c,6)+line("M-48 -28H48M-48 -78H48",8,"#3b4046")+line("M-16 0C-22 -40 -22 -66 -16 -104M16 0C22 -40 22 -66 16 -104",2.5,INK,0.5),f"translate({f(x)} {f(y)}) scale({f2(s)})")
def c_trader():
    b=sky(W0,H0,[(0,"#9fc0c9",1),(0.6,"#f0e2bd",1)])+skyline(W0,150,12,"#8aa3a6",0.8)
    b+=rect(40,70,1000,330,"#d8c49c")+line("M40 400V70H1040V400",6)+shp("M10 74L60 14H1020L1070 74Z","#8a4a34",6)+hat("M10 74L60 14H1020L1070 74Z",0,12,3,INK,0.35)                  # upstairs: the pin shop, front removed
    b+="".join(window(x,104,96,118,"#cfe3e6",2,3) for x in(96,300,504,708,912))+rect(40,372,1000,30,"#e2c48c")+seg(40,374,1040,374,4)
    b+=table(74,312,930,62,"#a9793f",16,6)
    step=[("draws",MGT,"cap"),("straightens","#5d7f86",None),("cuts",ECO,"cap"),("points",GREEN,None),("heads","#7c2f45","cap")]
    for i,(n,c,h) in enumerate(step): b+=pers(150+i*196,372,196,top=c,bottom="#4a4038",apron=LINEN if i%2 else None,hat_=h,hatc="#3a3a40",style=("short","short","short","short","bun")[i],skin=(SKIN,"#e6bd97","#ecc5a0","#d9b48c",SKIN)[i],arms=(((6,-64),(20,-56)),((10,-62),(24,-52))))
    b+=table(74,312,930,62,"#a9793f",16,6)
    b+=line("M84 306H330",4,STEEL_L)+dot(98,296,20,STEEL,4)+line("M300 306H392M420 306H500",4,STEEL_L)+"".join(seg(536+i*16,306,536+i*16,284,4,STEEL_L) for i in range(6))+"".join(line(f"M{736+i*18} 308L{744+i*18} 282",4,STEEL_L) for i in range(5))+"".join(line(f"M{930+i*18} 308V282",4,STEEL_L)+circle(930+i*18,280,5,BRASS_L,1,f'stroke="{INK}" stroke-width="2"') for i in range(4))
    b+=text("one draws · another straightens · a third cuts · a fourth points · a fifth grinds the top","felli",25,540,394,INK,maxw=960)+rect(0,400,W0,280,"#b9764c")+hat("M0 400H1080V680H0Z",0,20,3,"#7d4527",0.5)+seg(0,402,W0,402,6)
    for x,s,c in((40,"BUTCHER",MGT),(390,"BREWER",GREEN),(740,"BAKER",ECO)): b+=rect(x,470,300,216,"#3a2a20")+line(f"M{x} 686V470H{x+300}V686",7)+"".join(poly([(x-8+i*39.5,470),(x+31.5+i*39.5,470),(x+31.5+i*39.5+4,500),(x-8+i*39.5,500)],c if i%2 else CREAM) for i in range(8))+line(f"M{x-8} 470H{x+308}V500H{x-8}Z",5)+sign(x+150,410,s,230,INK,"#f0d694",48,34)
    b+="".join(ham(80+i*56,560,0.9) for i in range(5))+"".join(barrel(430+i*92,640,0.86,(WOOD,"#9a6f3f")[i%2]) for i in range(3))+"".join(loaf(784+i*70,556,0.72) for i in range(4))+seg(750,560,1030,560,6,WOOD_L)+"".join(loaf(796+i*70,616,0.72,"#d9a352") for i in range(4))
    b+=rect(0,686,W0,120,"#a39a86")+seg(0,686,W0,686,5)+"".join(line(f"M{x} {700+(x//60%3)*30}q24 -10 48 0",3,INK,0.3) for x in range(0,1080,40))
    b+=pers(200,770,262,top="#c9b79a",bottom="#4a4038",apron=CREAM,hat_="cap",hatc="#8c5a3a",arms=(((10,-64),(22,-58)),((12,-60),(26,-54))))+pers(330,776,258,flip=True,top="#5d7f86",bottom="#7d8f94",body="skirt",style="bun",hat_="mob",hatc=CREAM,arms=(((8,-62),(22,-56)),((12,-60),(24,-52))))+ham(262,640,0.5)
    b+=pers(840,772,262,top="#ead9b0",bottom="#5a4634",apron=CREAM,hat_="mob",hatc=CREAM,style="short",arms=(((10,-64),(24,-60)),((12,-60),(28,-56))))+pers(990,778,268,flip=True,top="#4d3a63",bottom="#c9b79a",hat_="tricorne",hatc=INK,style="long",hair_="#cfc6b4",arms=(((10,-62),(24,-58)),((13,-60),(28,-54))))+loaf(908,620,0.5)+coin(934,640,13,BRASS_L,"",4)
    return b+pers(560,782,250,top="#6b5a4a",bottom="#3a2f27",hat_="tricorne",hatc="#2a211d",style="long",hair_="#b9ad98",arms=(((-13,-60),(-10,-46)),((11,-64),(9,-78))))
# --------------- III. The pair of hands
def monitor(x,y,s,side=0):
    """Owen's four-sided block; the side turned to the front was yesterday's report."""
    C=["#f7f3e6","#e6bf45","#2f5f9a","#22252c"]; return g(line("M0 -96V-62",5)+shp("M0 -70L36 -40V40L0 64L-36 40V-40Z","#efe6cf",5)+poly([(-36,-40),(0,-22),(0,64),(-36,40)],C[side])+poly([(36,-40),(0,-22),(0,64),(36,40)],C[(side+1)%4])+line("M0 -70L36 -40V40L0 64L-36 40V-40ZM-36 -40L0 -22L36 -40M0 -22V64",5),f"translate({f(x)} {f(y)}) scale({f2(s)})")
def frame_(x,y,s,seed=1):
    """A spinning frame: a rail of spindles, drawn from the side."""
    return g(shp("M-210 0V-150H-190V0ZM190 0V-150H210V0Z","#3f4a55",5)+shp(rr(-222,-168,444,22,4),"#56636f",5)+shp(rr(-222,-66,444,18,4),"#56636f",5)+"".join(shp(f"M{-196+i*28} -66V-112H{-184+i*28}V-66Z","#f3ecd9",3)+line(f"M{-190+i*28} -112V-128",3)+line(f"M{-190+i*28} -128L{-178+i*28} -168",1.4,"#f7f2e4") for i in range(14))+"".join(shp(rr(-200+i*58,-206,42,38,8),"#efe6cf",4) for i in range(7)),f"translate({f(x)} {f(y)}) scale({f2(s)})")
def c_hands():
    b=rect(0,0,W0,560,"#59483a")+hat("M0 0H1080V560H0Z",0,15,2.6,INK,0.28)+"".join(window(x,150,150,250,"#223348",3,5,True) for x in(46,270,660,884))+"".join(circle(x+75+dx,240+dy,2.4,"#f4dfa0",0.9) for x in(46,270,660,884) for dx,dy in((-40,60),(-20,72),(10,66),(30,80),(46,58)))
    b+=floor(560,W0,H0,"#8a6a48")
    b+=shp(rr(-10,64,1100,16,4),STEEL,5)+"".join(gear(x,72,r,n,STEEL,0.18,0.3,5,4) for x,r,n in((160,46,14),(236,34,10),(860,46,14),(934,30,9)))+"".join(line(f"M{x-22} 72L{x-40} {y}M{x+22} 72L{x+40} {y}",7,"#6b4226") for x,y in((400,430),(700,430)))+"".join(dot(x,72,24,BRASS,5) for x in(400,700))+"".join(dot(x,440,44,"#56636f",6)+line(ell(x,440,28,28),4) for x in(400,700))
    b+=glow(540,110,330,"#ffcf7a",0.5)+frame_(300,592,0.94)+frame_(800,592,0.94)
    W=[(120,1,"bun","skirt","#6f7f86","scarf",LINEN,0),(330,0,"bun","skirt","#8a6a5a",None,"#c9b79a",1),(790,2,"short","trousers","#5d6b52","cap",None,2),(985,3,"bun","skirt","#7a5a66","scarf",LINEN,0)]
    for x,sd,st,bd,c,h,ap,k in W: b+=pers(x,700,262,flip=x>540,top=c,bottom=mix(c,"#000000",0.4),body=bd,style=st,hat_=h,hatc="#b9ad98" if h=="scarf" else "#3a2f27",apron=ap,skin=(SKIN,"#ecc5a0","#e2b48c")[k],arms=(((8,-64),(22,-64)),((12,-62),(26,-58))))
    b+=shp("M452 800L486 640H594L628 800Z","#7d8c97",6)+gear(540,470,168,22,"#8d98a0",0.14,0,8,0)+circle(540,470,112,"#e9dfc8",1,f'stroke="{INK}" stroke-width="7"')+g(shp(HAND,SKIN,8)+line("M-58 8L-52 30M-24 -26L-20 0M16 -26L16 2M52 -12L46 14",4,SKIN_D),"translate(540 480) scale(0.64)")
    return b+"".join(monitor(x,366,0.66,sd) for x,sd in((206,0),(416,1),(664,2),(874,3)))
# --------------- IV. The measured mind
def glassw(x,y,s,fill=1.0,op=1): return g(shp("M-46 -120H46L36 0H-36Z","#dfeef0",0,"none",0.55)+clip("M-46 -120H46L36 0H-36Z",rect(-50,-112*fill,100,130,"#6fb0c4",0,0.95))+line("M-46 -120H46L36 0H-36Z",6)+line("M-34 -106L-28 -16",4,"#ffffff",0.8),f"translate({f(x)} {f(y)}) scale({f2(s)})")
def c_senses():
    b=rect(0,0,W0,H0,"#2f5148")+hat("M0 0H1080V600H0Z",45,22,2.4,"#1c3630",0.7)+bookcase(-30,40,300,470,5,0.9)+window(850,70,200,330,"#dfe6d0",3,5)
    b+=shp(rr(320,56,470,300,4),"#26302d",12,WOOD)+line("M320 56H790V356H320Z",4)+line("M366 316H750M366 316V90",5,"#e9e4d2")+path("M366 124C420 210 520 276 740 298",stroke="#e9e4d2",w=6)+"".join(rect(384+i*58,316-h,34,h,"#e9e4d2",2,0.38) for i,h in enumerate((160,104,68,44,28,18)))+text("worth of one more glass","felli",30,570,112,"#e9e4d2")
    b+=table(40,560,1000,240,WOOD,26,2)+rect(40,560,1000,10,WOOD_L,0,0.5)+"".join(glassw(x,560,k,0.9) for x,k in((520,1.05),(612,0.86),(690,0.68),(754,0.52),(804,0.38)))
    b+=g(shp(rr(-90,-20,180,20,4),WOOD_D,5)+shp("M-8 -20V-330H8V-20Z",BRASS,5)+shp(rr(-60,-344,130,16,4),BRASS,5)+line("M56 -336L104 -120",5)+line("M56 -336L20 -118",3.5,INK,0.35)+dot(106,-106,26,BRASS_L,6)+circle(20,-106,24,BRASS,0.3)+line("M-6 -78A268 268 0 0 0 130 -78",4),"translate(140 560)")
    b+=g("".join(line(f"M0 -120m{-r} 0a{r} {r} 0 0 1 {2*r} 0",5,"#a9c8e4",round(0.9-r/190,2)) for r in range(40,150,26))+shp(rr(-50,-24,100,24,4),"#c9a46a",5)+line("M0 -24V-60M-26 -190V-86C-26 -54 26 -54 26 -86V-190",12,INK)+line("M0 -24V-60M-26 -190V-86C-26 -54 26 -54 26 -86V-190",6,STEEL_L),"translate(1002 560) scale(0.84)")
    b+=pers(896,796,386,flip=True,top=PSY,bottom=INK,style="short",hair_="#8c8274",collar=CREAM,arms=(((10,-66),(22,-64)),((14,-66),(26,-60))))+pers(345,800,380,top="#6b5a4a",bottom="#2a211d",style="curly",hair_="#5a3a24",collar=CREAM,arms=(((-13,-60),(-10,-48)),((12,-64),(20,-70))))
    return b+PA.dial(424,528,40,70,70,4,False)
# --------------- V. The motion to improve
def swirl(P,seed=1,col="#ffe9a8",r=4.2,gap=17):
    """Dots of light along a path, like a lamp on a moving hand."""
    o=""; carry=0
    for (x0,y0),(x1,y1) in zip(P,P[1:]):
        d=math.hypot(x1-x0,y1-y0); t=carry
        while t<d: o+=circle(x0+(x1-x0)*t/d,y0+(y1-y0)*t/d,r,col); t+=gap
        carry=t-d
    return o
def chassis(x,y,s,stage=3): return g((shp("M-150 -64H90L150 -58V-40H-150Z","#2a2f38",5) if stage>0 else "")+(shp("M80 -64V-112H150C162 -112 166 -84 166 -60Z","#2a2f38",5)+line("M96 -104V-70M112 -104V-70M128 -104V-70",3,"#59626e") if stage>1 else "")+(shp("M-140 -64V-120H-90V-92H-10V-64Z","#8c2f22",5)+shp("M20 -64V-104H34V-64Z",WOOD,4) if stage>2 else "")+(line("M-150 -186H60M-140 -186V-120M50 -186L70 -104",6) if stage>3 else "")+"".join(dot(wx,-34,34,"#d9cdb0",7)+"".join(seg(wx,-34,*pol(wx,-34,30,a),3) for a in range(0,360,30))+dot(wx,-34,8,INK,2) for wx in(-104,112)),f"translate({f(x)} {f(y)}) scale({f2(s)})")
def brickwall(x,y,n,m,bw=62,bh=26,seed=1,full=None):
    r=random.Random(seed); return "".join(shp(rr(x+i*bw+(bw/2 if j%2 else 0),y-(j+1)*bh,bw-3,bh-3,2),mix("#b5543a","#8f3b26",r.random()),3) for j in range(m) for i in range(n-(1 if full and j>=full else 0)))
def c_motion():
    b=rect(0,0,W0,H0,"#141b28")+"".join(seg(x,0,x,600,1.8,"#7f93ad",0.34) for x in range(20,1080,52))+"".join(seg(0,y,W0,y,1.8,"#7f93ad",0.34) for y in range(24,600,52))
    b+=rect(0,600,W0,200,"#3a342e")+seg(0,600,W0,600,5)+shp(rr(-20,250,1130,22,3),"#59626e",5)+"".join(dot(x,284,12,"#8d98a0",4) for x in range(14,1080,54))+"".join(chassis(x,262,0.66,k) for x,k in((130,1),(400,2),(670,3),(950,4)))
    b+="".join(line(f"M{x} 296V600",9,"#2a313c") for x in(40,1040))
    b+=brickwall(420,620,6,5,seed=3,full=3)+"".join(shp(rr(150+(i%2)*8,620-(i+1)*26,60,23,2),"#a84a31",3) for i in range(5))
    P=lambda pts:[(a,b_) for a,b_ in pts]; r=random.Random(4)
    loop=[(188+ (460-188)*t+math.sin(t*9)*14, 520-math.sin(t*math.pi)*150+math.cos(t*7)*10) for t in[i/40 for i in range(41)]]; loop2=[(192+(470-192)*t,540-math.sin(t*math.pi)*64) for t in[i/40 for i in range(41)]]
    b+=path("M"+"L".join(f"{f(x)} {f(y)}" for x,y in loop),stroke="#ffd978",w=16,op=0.14)+swirl(loop,r=3.6,gap=13)+path("M"+"L".join(f"{f(x)} {f(y)}" for x,y in loop2),stroke="#ff9a5a",w=16,op=0.16)+swirl(loop2,col="#ffb27a",r=5,gap=24)
    b+=pers(330,742,330,top=ECO,bottom="#3f4a55",hat_="cap",hatc="#5a4634",ink=1.2,skin="#d9a87c",arms=(((-10,-64),(-26,-70)),((14,-70),(28,-72))))+circle(240,511,13,"#fff3c8")+glow(240,511,60,"#ffe08a",0.8)+circle(424,505,13,"#fff3c8")+glow(424,505,60,"#ffe08a",0.8)
    b+=pers(884,760,352,flip=True,top="#6f7f86",bottom="#20262f",hat_="bowler",hatc="#0f1218",collar=CREAM,arms=(((8,-62),(18,-56)),((14,-70),(27,-80))))
    b+=g(shp(rr(-46,-60,92,120,5),WOOD,5)+rect(-36,-48,72,100,CREAM)+"".join(line(f"M-28 {-34+i*14}H{(20,6,26,14,24,10)[i]}",3,INK,0.7) for i in range(6))+shp(rr(-16,-68,32,16,3),STEEL,4),"translate(812 566) rotate(8)")
    return b+shp(rr(775,376,18,24,3),BRASS,4)+PA.dial(784,436,48,132,132,5,False)+glow(784,436,90,"#ffe9a8",0.22)
# --------------- VI. The post in a chart
def desk(x,y,s,seed=1,lamp=True): return g(shp(rr(-74,-56,148,12,2),WOOD,4)+shp(rr(-66,-44,40,44,2),WOOD_D,4)+shp(rr(34,-44,30,44,2),WOOD_D,4)+(poly([(30,-88),(66,-88),(86,-56),(8,-56)],"#ffe9a8",0.45)+shp("M42 -56V-90H52V-56Z",BRASS,3)+shp("M24 -88H72L60 -108H36Z",GREEN,3.5) if lamp else "")+rect(-24,-61,38,5,CREAM)+rect(-20,-66,34,5,"#d9cdb0"),f"translate({f(x)} {f(y)}) scale({f2(s)})")
def c_post():
    b=sky(W0,H0,[(0,"#30405c",1),(0.55,"#7d8fa0",1),(0.8,"#c9b79a",1)])+skyline(W0,560,21,"#2c3950",1.0)
    L=[(1,104),(3,232),(5,360),(7,488)]; top=70; hh=128
    for j,(n,y) in enumerate(L):
        w=134*n+40 if n<7 else 1000; x0=540-w/2; b+=rect(x0,y-hh+34,w,hh+2,["#e9d6aa","#dfcaa0","#d3bd94","#c8b189"][j])+line(f"M{f(x0)} {y+36}V{y-hh+34}H{f(x0+w)}V{y+36}",6)+shp(rr(x0-12,y+30,w+24,12,2),"#5a4634",4)
        for i in range(n):
            x=540+(i-(n-1)/2)*(w-30)/n; c=[MGT,GREEN,"#6b5a4a","#56636f"][j]; b+=g(PA.person(seat=True,top=c,bottom=INK,style=("short","short","bob","bald")[(i+j)%4] if j else "short",hair_=("#2a211d","#6b4226","#8c8274")[i%3],skin=(SKIN,"#ecc5a0","#d9b48c")[(i+j)%3],collar=CREAM,arms=(((8,-62),(20,-60)),((12,-60),(24,-56)))),f"translate({f(x-20)} {y+30}) scale(0.94)")+desk(x+16,y+30,0.62,1,True)
    b+=rect(0,530,W0,270,"#2a1f2e")+shp(rr(-10,524,1100,16,2),"#5a4634",5)+hat("M0 540H1080V800H0Z",12,18,3,"#120c16",0.8)
    b+=shp("M150 726C150 690 168 676 200 676H560C610 640 660 640 690 660C712 676 712 706 700 726V744H150Z","#7c2f45",7)+hat("M150 726C150 690 168 676 200 676H560C610 640 660 640 690 660C712 676 712 706 700 726V744H150Z",20,12,3,INK,0.45)+"".join(shp(rr(x,744,16,32,3),WOOD_D,4) for x in(176,664))
    b+=g(inked(path("M-120 0C-120 -26 -90 -34 -60 -32L60 -36C84 -36 92 -20 92 0Z","#56636f")+path(ell(118,-22,22,18),SKIN)+path("M100 -38C116 -52 142 -40 140 -22C130 -34 116 -36 100 -30Z","#2a211d")+line("M-10 -14L40 -6",12,"#56636f")+circle(44,-5,7,SKIN),2.4),"translate(500 676) scale(1.18)")
    r=random.Random(5); b+="".join(circle(700+i*22,610-i*8+math.sin(i)*6,5+i*2.6,"#e9dfc8",1,f'stroke="{INK}" stroke-width="3"') for i in range(4))+shp("M790 600C770 560 810 548 834 556C850 534 900 536 916 556C950 544 1000 556 1000 590C1032 600 1026 650 996 656C990 690 930 700 906 682C876 704 820 696 812 668C776 666 770 622 790 600Z","#e9dfc8",6)
    b+=g(PA.maze_lines(6,3,-50,-50,17,3.5,PSY),"translate(858 618) scale(0.86)")+shp("M930 590l30 -22l30 22v40h-60z",MGT,4)+shp(rr(952,606,16,24,1),INK,2)
    return b+g(shp("M-46 0V-60C-46 -90 46 -90 46 -60V0Z","#4a3626",6)+shp(rr(-60,-46,20,46,8),"#4a3626",5)+shp(rr(40,-46,20,46,8),"#4a3626",5),"translate(70 776) scale(1.1)")+pers(76,776,196,top="#3a3f49",bottom=INK,seat=True,style="bald",hair_="#8c8274",collar=CREAM,arms=(((8,-62),(20,-58)),((12,-60),(24,-54))))
# --------------- VII. The member of a group
def lampshade(x,y,s,on=True,y0=0): return seg(x,y0,x,y-40*s,4)+g((poly([(-46,0),(46,0),(150,250),(-150,250)],"#ffe9a8",0.30) if on else "")+shp("M-52 4C-48 -30 -24 -42 0 -42C24 -42 48 -30 52 4Z",GREEN,5)+ellipse(0,5,30,9,"#fff3c4" if on else "#8a8f86"),f"translate({f(x)} {f(y)}) scale({f2(s)})")
def c_member():
    b=rect(0,0,W0,H0,"#e0c795")+hat("M0 0H1080V470H0Z",0,24,2.2,"#a98a55",0.5)+"".join(window(x,60,150,250,"#a9c4cc",3,4) for x in(40,250,680,890))+shp(rr(446,70,188,230,3),"#f4ecd6",6,WOOD)+line("M470 270H612M470 270V96",4)+line("M474 226L500 216L524 220L548 196L574 200L604 172",5,MGT)+text("output","felli",26,540,112,INK)
    b+=rect(0,470,W0,330,"#9a7a52")+seg(0,470,W0,470,5)+"".join(line(f"M{540+(i-9)*56} 470L{540+(i-9)*150} 800",2.4,INK,0.25) for i in range(19))
    b+="".join(lampshade(x,190,0.86) for x in(150,345,735,930))
    D=[("bun",MGT,SKIN,"#4a2f1e"),("bob","#5d7f86","#ecc5a0","#17110f"),("bun",ECO,"#e6bd97","#a3602e"),("bob",GREEN,"#d9b48c","#2a211d"),("bun","#7a5a86",SKIN,"#6b4226")]
    b+="".join(pers(118+i*196,640,300,top=c,bottom=mix(c,"#000000",0.45),body="skirt",style=st,skin=sk,hair_=hc,collar=CREAM,seat=False,flip=i in(1,3),arms=(((9,-63),(22,-58)),((12,-60),(26,-54)))) for i,(st,c,sk,hc) in enumerate(D))
    b+=table(20,476,1040,168,"#b9875a",18,4)+"".join(g(shp(rr(-34,-30,68,30,3),"#59626e",4)+dot(-16,-34,9,BRASS_L,3)+dot(12,-34,9,COPPER,3)+line("M-16 -34C-8 -58 4 -58 12 -34",3),f"translate({216+i*196} 476)") for i in range(4))
    b+="".join(path(f"M{118+i*196+50} 330Q{216+i*196} 296 {118+(i+1)*196-50} 330",stroke=MGT,w=5,extra='stroke-dasharray="2 12"') for i in range(4))
    b+=pers(700,794,330,flip=True,top="#6f7f86",bottom="#2a2f3b",collar=CREAM,hair_="#8c8274",arms=(((9,-63),(21,-60)),((13,-62),(24,-62))),ink=1.1)+g(shp(rr(-40,-54,80,108,4),WOOD,5)+rect(-31,-44,62,88,CREAM)+"".join(line(f"M-24 {-30+i*15}H{(20,4,22,12,18)[i]}",3,INK,0.7) for i in range(5)),"translate(612 594) rotate(9)")
    return b
# --------------- VIII. The creature of moods
def umbrella(x,y,s,c=INK): return g(line("M0 -4V96",5)+shp("M-84 0C-80 -58 -40 -84 0 -84C40 -84 80 -58 84 0C70 -14 44 -14 30 0C16 -14 -16 -14 -30 0C-44 -14 -70 -14 -84 0Z",c,5)+line("M-30 0C-26 -40 -14 -70 0 -84C14 -70 26 -40 30 0",3,INK,0.6),f"translate({f(x)} {f(y)}) scale({f2(s)})")
def crane(x,y,s,c=ECO,flip=False): return g(line("M-20 0V-420M20 0V-420"+"".join(f"M-20 {-i*42}L20 {-(i+1)*42}M20 {-i*42}L-20 {-(i+1)*42}" for i in range(10)),6,c)+line("M-120 -420H330M-120 -420L0 -490L330 -420M0 -490V-420M-120 -420V-396"+"".join(f"M{30+i*50} -420L{55+i*50} {-478+(i*11)}" for i in range(5)),6,c)+shp(rr(-134,-404,50,44,3),"#59626e",5)+shp(rr(-34,-452,44,36,3),CREAM,4)+line("M270 -420V-196",3),f"translate({f(x)} {f(y)}) scale({f2(-s if flip else s)} {f2(s)})")
def c_moods():
    u,d=lin([(0,"#2a3548",1),(0.46,"#59677a",1),(0.62,"#d9b778",1),(1,"#f3d48c",1)],0,0,1,0.25); b=d+rect(0,0,W0,H0,u)+glow(930,150,300,"#fff3c4",0.9)+circle(930,150,66,"#ffe9a8",1,f'stroke="{INK}" stroke-width="5"')
    b+=rect(0,560,W0,240,"#6c675c")+path("M560 560H1080V800H700Z","#a58d5c")+seg(0,560,W0,560,5)
    b+=shp("M20 236L250 120L480 236Z","#c9c0a8",7)+shp(rr(20,236,460,34,2),"#d9d0b8",6)+rect(36,270,428,292,"#4a4d55")+"".join(column(x,272,566,50,"#d4cbb4") for x in(64,150,350,436))+shp(rr(206,350,88,212,2),"#2a211d",6)+line("M250 350V562",4,BRASS)+text("SAVINGS BANK","fell",34,250,262,INK,0.03,maxw=400)+g(shp(rr(-74,-26,148,52,3),CREAM,5)+text("CLOSED","slab",28,0,10,INK,0.02,maxw=122),"translate(250 440) rotate(-5)")
    b+=g(shp(CLOUD,"#3a4456",8)+hat(CLOUD,30,15,4,INK,0.45),"translate(150 76) scale(1.15)")+g(shp(CLOUD,"#4a566a",8)+hat(CLOUD,30,15,4,INK,0.4),"translate(520 84) scale(1.0)")+shp("M560 126L506 226H546L520 316L604 196H564L596 126Z",GAS,6)
    r=random.Random(8); b+="".join(line(f"M{f(x)} {f(y)}l-10 40",3,"#c9d8e4",round(r.uniform(0.25,0.6),2)) for x,y in((r.uniform(-10,620),r.uniform(120,760)) for _ in range(110)))
    Q=[(66,"bowler","#4a4038"),(150,None,"#6b5a4a"),(236,"cap","#3f4a55"),(322,"fedora","#5a4634"),(408,None,"#4d5a55"),(490,"cap","#6f5a5a")]
    for i,(x,h,c) in enumerate(Q): b+=pers(x,762-(i%2)*8,268,flip=True,top=c,bottom="#22262e",hat_=h,hatc="#1c2028",style="bob" if i in(1,4) else "short",body="skirt" if i in(1,4) else "trousers",lean=10,skin=(SKIN,"#ecc5a0","#d9b48c")[i%3],arms=(((-12,-60),(-9,-46)),((12,-60),(11,-46))))
    b+=umbrella(140,508,0.8,"#22262e")+umbrella(398,508,0.8,"#7c2f45")
    # the works: a bridge going up on borrowed money
    b+=crane(690,560,0.86,MGT)+shp("M600 512H1090V540H600Z","#8d98a0",6)+"".join(shp(f"M{x} 540H{x+40}L{x+46} 640H{x-6}Z","#b9b09a",5) for x in(640,820,1000))+line("M680 540Q740 474 800 540M860 540Q920 474 980 540",8,"#59626e")+shp("M900 392H964V430H900Z",MGT,5)
    b+=pers(800,512,140,top=ECO,bottom="#3f4a55",hat_="cap",hatc="#5a4634",ink=1.4,arms=(((10,-66),(20,-72)),((12,-64),(24,-66))))+pers(1016,512,140,flip=True,top="#5d7f86",bottom="#3a2f27",hat_="cap",hatc="#3a3a40",ink=1.4,arms=(((10,-66),(20,-72)),((12,-62),(24,-58))))
    b+=pers(650,780,286,top="#6f5a4a",bottom="#2a2f3b",hat_="fedora",hatc="#2a211d",collar=CREAM,arms=(((-12,-60),(-9,-46)),((12,-66),(26,-72))))+pers(880,784,276,flip=True,top="#8a6a3a",bottom="#3f4a55",hat_="cap",hatc="#3a3a40",arms=(((8,-62),(20,-60)),((12,-60),(26,-60))))+g(line("M-20 -90L30 130",9,WOOD)+line("M-20 -90L30 130",4,WOOD_L)+shp("M-42 -94C-40 -140 -10 -150 0 -146C8 -130 2 -104 -4 -90Z",STEEL,5),"translate(800 640) rotate(18)")
    return b+shp(rr(944,640,120,118,4),WOOD_L,6)+text("WORKS","slab",25,1004,690,INK,maxw=94)+text("AHEAD","slab",25,1004,726,INK,maxw=94)+seg(980,758,980,800,8)+seg(1028,758,1028,800,8)
# --------------- IX. The problem solver with limits
def c_limited():
    b=rect(0,0,W0,H0,"#10182a"); n,m=18,13; c=62; r=random.Random(12); W,p=PA.maze(18,31); x0,y0=-18,-60
    d="".join(f"M{f(x0+a*c)} {f(y0+b_*c)}L{f(x0+u*c)} {f(y0+v*c)}" for a,b_,u,v in W if b_<=14 and v<=15); ins=lambda k,q: line(d,k,q)
    cx,cy=520,436; b+=ins(13,"#0a0f1c")+ins(7,"#33415f"); u,df=rad([(0,"#ffe9a8",1),(0.42,"#f7cf72",0.92),(0.8,"#c98a2e",0.5),(1,"#c98a2e",0)])
    b+=df+circle(cx,cy,290,u)+clip(ell(cx,cy,236,236),ins(16,INK)+ins(8,"#8a4a34"))
    door=lambda x,y,s,cc,op,t: g(glow(0,-60,130,"#ffe9a8",op)+shp("M-44 0V-90C-44 -140 44 -140 44 -90V0Z",cc,7)+dot(26,-52,6,BRASS_L,3),f"translate({x} {y}) scale({s})")+shp(rr(x-112,y+12,224,44,5),CREAM,5)+text(t,"fell",28,x,y+43,INK,maxw=204)
    b+=door(744,430,0.9,GREEN,0.55,"GOOD ENOUGH")+g(door(934,166,0.9,"#59626e",0.12,"THE BEST"),"","opacity=\"0.62\"")+g(door(156,690,0.9,"#59626e",0.12,"THE BEST?"),"","opacity=\"0.62\"")
    b+=pers(cx,590,300,top=PSY,bottom="#20262f",collar=CREAM,hair_="#4a2f1e",arms=(((-12,-60),(-9,-46)),((13,-70),(24,-76))),ink=1.2)
    return b+g(line("M0 -60C-24 -60 -24 -40 -20 -34H20C24 -40 24 -60 0 -60",5)+shp("M-24 -34H24L30 34H-30Z","#ffe9a8",6)+shp(rr(-32,34,64,14,3),BRASS,5)+shp("M0 22C-14 10 -8 -8 0 -22C8 -8 14 10 0 22Z","#f0862e",3)+line("M-10 -34L-13 34M10 -34L13 34",3),"translate(594 424)")+glow(594,424,120,"#fff3c4",0.7)
# --------------- X. The part of a system
def andon(x,y,lit=3): return shp(rr(x,y,300,92,6),"#22262e",7)+"".join(shp(rr(x+16+i*56,y+18,46,56,4),(GAS if i==lit else "#3f5a50"),4)+text(str(i+1),"slab",34,x+39+i*56,y+58,INK if i==lit else "#9fb8aa") for i in range(5))
def radio(x,y,s,k=1): return g(shp(rr(-60,-76,120,76,8),"#b9683a",6)+shp(rr(-48,-64,58,52,4),"#3a2a20",4)+"".join(seg(-44,-58+i*9,6,-58+i*9,2.4,BRASS_L) for i in range(6))+(dot(34,-46,14,CREAM,4)+dot(24,-20,6,CREAM,3)+dot(44,-20,6,CREAM,3) if k else ""),f"translate({f(x)} {f(y)}) scale({f2(s)})")
def c_system():
    b=rect(0,0,W0,470,"#bcd0cc")+"".join(window(x,40,220,190,"#dcebe6",4,3) for x in(30,830))+rect(0,470,W0,330,"#8d9a92")+seg(0,470,W0,470,5)+"".join(line(f"M{540+(i-9)*56} 470L{540+(i-9)*150} 800",2.4,INK,0.2) for i in range(19))
    b+=circle(540,176,150,CREAM,1,f'stroke="{INK}" stroke-width="7"')+"".join(PA.arc_arrow(540,176,108,i*90+8,i*90+84,26,c,56) for i,c in enumerate((MGT,ECO,PSY,GREEN)))+"".join(text(t,"fell",24,*[p+q for p,q in zip(PA.pol(540,176,48,45+i*90),(0,8))],INK) for i,t in enumerate(("plan","do","study","act")))
    b+=andon(40,262,3)+line("M0 366H1080",5,INK)+line("M0 366H1080",2,MGT)
    C=[("#5d7f86","cap",SKIN),(GREEN,None,"#e6bd97"),("#5d7f86","cap","#8a5a3c")]
    b+=pers(150,640,286,top=C[0][0],bottom="#3f4a55",hat_="cap",hatc="#2f4a52",arms=(((9,-63),(22,-58)),((12,-60),(26,-55))))+pers(420,640,286,flip=True,top=C[1][0],bottom="#3a3f49",body="skirt",style="bob",skin="#e6bd97",arms=(((9,-63),(22,-58)),((12,-60),(26,-55))))
    b+=pers(700,644,292,top="#5d7f86",bottom="#3f4a55",hat_="cap",hatc="#2f4a52",skin="#b98a62",arms=(((8,-62),(20,-55)),((10,-84),(15,-95))))+line("M743 366V384",5,MGT)+dot(743,368,8,MGT,3)
    b+=shp(rr(-20,500,820,26,3),"#59626e",6)+"".join(dot(x,540,12,"#8d98a0",4) for x in range(10,800,48))+"".join(line(f"M{x} 552V690",10,"#3f4a55") for x in(60,740))+"".join(radio(x,498,0.86,k) for x,k in((70,1),(285,1),(524,1),(644,0)))+g(line("M-22 -30L22 14M22 -30L-22 14",9,MGT),"translate(644 456)")
    b+=pers(840,776,300,flip=True,top=ECO,bottom="#3a2f27",collar=CREAM,style="curly",hair_="#17110f",skin="#8a5a3c",arms=(((8,-64),(20,-70)),((12,-62),(24,-66))))+pers(985,784,300,flip=True,top=MGT,bottom="#2a2f3b",body="skirt",style="bun",hair_="#4a2f1e",collar=CREAM,arms=(((8,-62),(18,-52)),((12,-60),(20,-50))))+g(shp(rr(-34,-46,68,92,4),WOOD,5)+rect(-26,-37,52,74,CREAM)+line("M-18 -20H16M-18 -4H8M-18 12H18",3,INK,0.7),"translate(916 628) rotate(8)")
    return b+pers(560,800,296,top="#7a5a86",bottom="#22262e",collar=CREAM,style="short",hair_="#8c8274",arms=(((8,-62),(20,-56)),((12,-64),(26,-70))))
# --------------- XI. The predictable mistake
def wheel(x,y,R,hub="#f4ecd6",a0=0):
    C=[MGT,CREAM,PSY,CREAM,ECO,CREAM,GREEN,CREAM]*2; n=16; o=dot(x,y,R+14,WOOD,8); L={1:"65",3:"80",5:"25",7:"40",9:"10",11:"55",13:"30",15:"95"}
    for i in range(n): (x0,y0),(x1,y1)=PA.pol(x,y,R,a0+(i-0.5)*360/n),PA.pol(x,y,R,a0+(i+0.5)*360/n); o+=shp(f"M{f(x)} {f(y)}L{f(x0)} {f(y0)}A{f(R)} {f(R)} 0 0 1 {f(x1)} {f(y1)}Z",C[i],4)
    for i,t in L.items(): px,py=PA.pol(x,y,R*0.78,a0+i*360/n); o+=text(t,"slab",R*0.17,px,py+R*0.06,INK)
    return o+dot(x,y,R*0.16,BRASS,6)+"".join(circle(*PA.pol(x,y,R+7,i*360/n+11),5,"#ffe9a8") for i in range(n))
def tent(x,y,w,h,c1,c2): n=8; return "".join(shp(f"M{f(x+w/2)} {f(y)}L{f(x+w*i/n)} {f(y+h*0.42)}V{f(y+h)}H{f(x+w*(i+1)/n)}V{f(y+h*0.42)}Z",c1 if i%2 else c2,4) for i in range(n))+"".join(shp(f"M{f(x+w*i/n)} {f(y+h*0.42)}H{f(x+w*(i+1)/n)}C{f(x+w*(i+1)/n)} {f(y+h*0.52)} {f(x+w*i/n)} {f(y+h*0.52)} {f(x+w*i/n)} {f(y+h*0.42)}Z",c2 if i%2 else c1,4) for i in range(n))+line(f"M{f(x+w/2)} {f(y)}V{f(y-40)}",5)+path(f"M{f(x+w/2)} {f(y-40)}l44 12l-44 12z",c1,INK,4)
def c_off():
    b=sky(W0,600,[(0,"#1c2340",1),(0.55,"#5a3f66",1),(1,"#e38a5a",1)])+stars(W0,260,60,4)+tent(20,250,270,350,MGT,CREAM)+tent(800,260,270,340,PSY,CREAM)+rect(0,590,W0,210,"#6b5236")+seg(0,590,W0,590,5)
    b+=line("M0 60Q270 160 540 60Q810 160 1080 60",4)+"".join((lambda y: glow(x,y+10,32,"#ffe9a8",0.4)+circle(x,y+10,9,(GAS,"#ff9a7a","#9fd0e4")[i%3],1,f'stroke="{INK}" stroke-width="3"'))(60+200*((x%540)/540)*(1-(x%540)/540)) for i,x in enumerate(range(30,1080,60)))
    b+=line("M250 620L330 330L410 620",12,WOOD_D)+wheel(330,350,150,a0=202.5)+shp("M312 172H348L330 214Z",BRASS_L,5)+shp(rr(210,566,240,60,6),INK,5)+text("SPIN, THEN GUESS","slab",25,330,606,"#f0d694",maxw=212)
    # the two lines, equal to the millimetre
    b+=shp(rr(506,150,280,176,6),CREAM,7,WOOD)+line("M546 214H746M572 188L546 214L572 240M720 188L746 214L720 240",7)+line("M546 278H746M520 252L546 278L520 304M772 252L746 278L772 304",7)+text("which is longer?","felli",26,646,182,INK)
    b+=table(480,548,330,150,WOOD,20,2)+shp(rr(480,520,330,34,4),"#7c2f45",5)+balance(626,430,0.24,13,coin(0,-62,60,BRASS_L),coin(0,-62,60,"#22252c"))
    b+=pers(168,776,300,top="#5d7f86",bottom="#2a2f3b",style="bob",hair_="#a3602e",body="skirt",arms=(((8,-66),(20,-76)),((12,-66),(24,-74))))+pers(512,784,292,flip=True,top=ECO,bottom="#3f4a55",style="short",arms=(((-12,-60),(-9,-46)),((11,-64),(9,-78))))
    b+=pers(772,786,300,top=MGT,bottom="#22262e",hat_="top",hatc=INK,collar=CREAM,arms=(((-12,-60),(-9,-46)),((13,-68),(25,-78))))+pers(960,784,290,flip=True,top="#4d3a63",bottom="#c9b79a",body="skirt",style="bun",hair_="#17110f",skin="#8a5a3c",arms=(((8,-62),(20,-60)),((12,-60),(26,-58))))
    return b+coin(872,614,24,BRASS_L,"",4)+coin(854,536,17,"#22252c","",4)
# --------------- XII. The learner
def rtable(x,y,w,c=WOOD): return shp(f"M{f(x-20)} {f(y)}V{f(y+w*0.34)}H{f(x+20)}V{f(y)}Z",mix(c,"#000000",0.3),6)+f'<ellipse cx="{f(x)}" cy="{f(y+10)}" rx="{f(w/2)}" ry="{f(w*0.13)}" fill="{mix(c,"#000000",0.35)}" stroke="{INK}" stroke-width="6"/><ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(w/2)}" ry="{f(w*0.13)}" fill="{c}" stroke="{INK}" stroke-width="6"/>'
def bubble(x,y,w,h,t,c=CREAM,k="felli",s=30,tail=1): return shp(f"M{f(x-w/2+18)} {f(y-h/2)}H{f(x+w/2-18)}Q{f(x+w/2)} {f(y-h/2)} {f(x+w/2)} {f(y-h/2+18)}V{f(y+h/2-18)}Q{f(x+w/2)} {f(y+h/2)} {f(x+w/2-18)} {f(y+h/2)}H{f(x+tail*20+14)}L{f(x+tail*34)} {f(y+h/2+32)}L{f(x+tail*20-16)} {f(y+h/2)}H{f(x-w/2+18)}Q{f(x-w/2)} {f(y+h/2)} {f(x-w/2)} {f(y+h/2-18)}V{f(y-h/2+18)}Q{f(x-w/2)} {f(y-h/2)} {f(x-w/2+18)} {f(y-h/2)}Z",c,5)+text(t,k,s,x,y+s*0.3,INK,maxw=w-24)
def c_learner():
    b=sky(W0,440,[(0,"#8fc0cc",1),(0.6,"#f6e3ae",1),(1,"#f7c873",1)])+glow(540,350,420,"#fff6d8",0.95)+circle(540,352,60,"#fff3c4",1,f'stroke="{INK}" stroke-width="4"')+"".join(line(f"M{f(PA.pol(540,352,78,a)[0])} {f(PA.pol(540,352,78,a)[1])}L{f(PA.pol(540,352,112 if a%30 else 140,a)[0])} {f(PA.pol(540,352,112 if a%30 else 140,a)[1])}",5,ECO) for a in range(-90,91,15))
    b+=path(hills(W0,360,24,14),"#8fa06a",INK,4)+path(hills(W0,420,16,3),"#7f9459",INK,4)
    F=["#a9b36a","#d9b95a","#8fa06a","#c2b45e","#93a86a","#cdaa50"]; b+="".join(shp(f"M{f(-200+i*250)} 800L{f(130+i*140)} 440H{f(260+i*140)}L{f(40+i*250)} 800Z",F[i%6],4) for i in range(7))+"".join(line(f"M{f(-200+i*250+k*48)} 800L{f(130+i*140+k*26)} 440",2,INK,0.22) for i in range(7) for k in range(1,5))
    b+=path("M530 424C470 470 610 500 520 560C440 610 520 690 420 800H640C700 700 600 640 660 580C730 520 590 480 562 424Z","#6fb0c4",INK,5)+"".join(line(dd,3.5,"#dff0f2",0.8) for dd in("M540 470q20 14 6 34","M560 590q-20 24 -10 50","M520 700q-14 26 -8 54"))
    b+=olive(120,520,1.0,6)+line("M118 516C80 560 60 600 -10 620",12,INK)+line("M118 516C80 560 60 600 -10 620",7,MGT)+line("M122 516C120 570 116 610 96 660",12,INK)+line("M122 516C120 570 116 610 96 660",7,ECO)+line("M128 516C170 550 190 590 250 606",12,INK)+line("M128 516C170 550 190 590 250 606",7,PSY)
    b+=pers(330,690,262,top=GREEN,bottom="#5a4634",body="skirt",hat_="scarf",hatc=ECO,skin="#6b4226",hair_="#17110f",arms=(((8,-62),(20,-56)),((12,-64),(24,-72))))+pers(520,668,250,top="#7a5a86",bottom="#2a2f3b",style="curly",hair_="#17110f",skin="#8a5a3c",collar=CREAM,arms=(((8,-62),(18,-54)),((-10,-62),(-16,-52))))+pers(700,668,250,flip=True,top="#5d7f86",bottom="#3f4a55",hat_="hard",hatc=ECO,arms=(((8,-62),(18,-54)),((12,-62),(20,-54))))+pers(890,690,262,flip=True,top=PSY,bottom="#e9dfc8",body="robe",style="long",hair_="#8c8274",skin="#d9b48c",arms=(((8,-62),(18,-54)),((12,-66),(16,-88))))
    b+=rtable(610,662,430)+g(shp(rr(-54,-70,108,70,6),"#3a4456",5)+rect(-44,-60,88,50,"#cfe3e6")+text("?","fell",50,0,-18,PSY)+shp("M-74 0H74L62 10H-62Z","#8d98a0",4),"translate(628 664)")+shp("M470 660l60 -8l10 26l-66 6z",CREAM,4)+shp("M720 654l62 6l-6 24l-66 -8z","#f0d694",4)+glassw(560,652,0.28)
    return b+bubble(890,370,250,76,"I got that wrong.",CREAM,"felli",33,-1)+bubble(352,342,244,76,"What did we miss?",CREAM,"felli",32,-1)

CH2=[c_member,c_moods,c_limited,c_system,c_off,c_learner]
CH1=[c_steward,c_trader,c_hands,c_senses,c_motion,c_post]
CH=CH1+CH2
#  title is taken from the head; years; question on the plate; pattern of the threads
CHAPTERS=[("steward","4th century BCE to 1377","How should a household be run well?","all"),("trader","1759 and 1776","What makes strangers deal fairly?","ep"),("hands","1800 to 1867","How much work can a day hold?","me"),("senses","1860 to 1885","Can a feeling be measured?","ep"),("motion","1909 to 1914","Is there one best way to do it?","mp"),("post","1900 to 1922","Who answers to whom?","apart"),
("member","1924 to 1947","What happens between people?","mp"),("moods","1929 to 1936","Why do whole crowds lose heart?","ep"),("limits","1944 to 1957","How do we choose without knowing everything?","all"),("system","1950 to 1960","Is it the person, or the system?","mp"),("mistake","1970 to 2008","Why do we go wrong in the same direction?","ep"),("learner","1990 to today","What do we still have wrong?","all")]
def chap(i): n,y,q,k=CHAPTERS[i]; return lambda: chapter(i+1,HEADS[i][1],y,q,"",k,CH[i]())
# =============== IDEA CARDS, 1000 x 1200. The drawing lives in a box 860 x 600 ===============
MU="#4a4234"                                                                                                    # quieter ink for notes
def T(s,x,y,size=30,anchor="mid",k="fellr",fill=INK,maxw=0): return text(s,k,size,x,y,fill,0.01,anchor,maxw) if maxw else text(s,k,size,x,y,fill,0.01,anchor)
def bx(x,y,w,h,s="",c=CREAM,size=28,fg=INK): return shp(rr(x-w/2,y-h/2,w,h,8),c,5)+(T(s,x,y+size*0.32,size,"mid","fellr",fg,w-18) if s else "")
def card(strands,title,who,body,note):
    b=rect(0,0,1000,1200,PAPER)+speckle(1000,1200,len(title)*13+7,120,["#8a6b3c","#5d4527"],(0.8,2.4),(0.06,0.2)); n=len(strands); o=""
    for i,k in enumerate(strands): x0=24+952*i/n; w=952/n; o+=rect(x0,24,w,70,STRAND[k])+text(k.upper(),"fell",30,x0+w/2,70,CREAM,0.10)+(seg(x0,24,x0,94,4,INK) if i else "")
    b+=o+line("M24 24H976V1176H24Z",5)+seg(24,94,976,94,5)+text(title,"fell",70,500,176,INK,maxw=880)+text(who,"fellr",32,500,226,MU,0.02,maxw=880)+line("M330 252H670",2.5,INK,0.6)
    t,n=wraptext(note,"fellr",38,500,1000,INK,840,1.24,"mid"); t,n=wraptext(note,"fellr",38,500,1030-(n-1)*23,INK,840,1.24,"mid")
    return b+g(body,"translate(70 296)")+t
def k_monitor():
    C=[("excellent",0),("good",1),("indifferent",2),("bad",3)]; b=seg(40,92,820,92,10,WOOD)+seg(40,92,820,92,3,INK,0.4)
    return b+"".join(monitor(130+i*200,290,1.9,sd)+T(n,130+i*200,470,36)+T(("white","yellow","blue","black")[i],130+i*200,512,28,fill=MU) for i,(n,sd) in enumerate(C))
def tree(P,E,r=16,c=CREAM,w=5): return "".join(seg(*P[a],*P[b],w) for a,b in E)+"".join(dot(x,y,r,cc,5) for (x,y),cc in((P[k],c if not isinstance(c,dict) else c.get(k,CREAM)) for k in P))
def k_chart1855():
    b=shp("M400 560C410 500 404 440 412 400H448C456 440 450 500 460 560C490 580 560 590 600 590H260C300 590 370 580 400 560Z","#7a6a52",6); r=random.Random(2)
    B=[(-1,400,60,240),(1,400,800,240),(-1,440,130,120),(1,440,730,120),(-1,410,300,60),(1,410,560,60)]
    for s_,y,x1,y1 in B:
        b+=path(f"M{430} {y}C{430} {y-90} {430+(x1-430)*0.45:.0f} {y1+90} {x1} {y1}","none",INK,17)+path(f"M{430} {y}C{430} {y-90} {430+(x1-430)*0.45:.0f} {y1+90} {x1} {y1}","none","#7a6a52",8)
        for t in(0.45,0.62,0.78,0.92):
            m=1-t; q=[m**3*a+3*m*m*t*b_+3*m*t*t*c+t**3*d for a,b_,c,d in((430,430,430+(x1-430)*0.45,x1),(y,y-90,y1+90,y1))]
            for k in(-1,1): ex,ey=q[0]+k*34,q[1]-30; b+=seg(*q,ex,ey,4)+dot(ex,ey,10,MOSS,3.5)
        b+=dot(x1,y1,17,MOSS,4)
    return b+bx(430,508,330,64,"president and directors",MGT,30,CREAM)+T("the people along each line",430,24,32)
def k_gantt():
    R=[("dig",0,2,1),("lay the pipe",1.5,3,1),("test",4,1,0.6),("fill in",4.6,1.6,0),("pave",5.8,2,0)]; X=lambda v:230+v*78; b="".join(seg(X(i),60,X(i),500,2,INK,0.22)+T(str(i+1),X(i)+39,44,28,fill=MU) for i in range(8))+seg(X(8),60,X(8),500,2,INK,0.22)+T("week",150,44,28,"mid",fill=MU)
    for j,(n,a,d,p) in enumerate(R): y=92+j*84; b+=T(n,212,y+36,34,"end")+rect(X(a),y+6,d*78-3,44,"#e3c7bb",4)+(rect(X(a),y+6,d*78*p-3,44,MGT,4) if p else "")+line(rr(X(a),y+6,d*78-3,44,4),3)
    return b+seg(X(4.6),62,X(4.6),524,6,INK)+T("today",X(4.6),562,32)+rect(232,574,34,22,MGT,3)+T("done",276,594,28,"start")+rect(372,574,34,22,"#e3c7bb",3)+T("planned",416,594,28,"start")
def k_motion():
    r=random.Random(9); P=[(80+(i%6)*62+r.uniform(-16,16),130+(i//6)*120+r.uniform(-34,34)) for i in range(19)]; Q=[(560,200),(600,130),(680,110),(740,170),(720,260),(770,330)]
    f_=lambda P,c: "".join(arrow(*a,*b_,5,c,20) for a,b_ in zip(P,P[1:]))+"".join(dot(x,y,8,CREAM,4) for x,y in P)
    return f_(P,"#8d867a")+f_(Q,MGT)+T("18 motions",245,500,46,k="fell")+T("5 motions",668,500,46,k="fell")+T("to lay one brick, before",245,546,30,fill=MU)+T("to lay one brick, after",668,546,30,fill=MU)+seg(470,80,470,560,3,INK,0.4)
def k_fayol5():
    N=["plan","organise","command","coordinate","control"]; b=""
    for i,n in enumerate(N): a0,a1=i*72-36,i*72+36; p=[PA.pol(430,300,R_,a) for R_,a in((270,a0+1.6),(270,a1-1.6),(120,a1-3),(120,a0+3))]; b+=shp(f"M{f(p[0][0])} {f(p[0][1])}A270 270 0 0 1 {f(p[1][0])} {f(p[1][1])}L{f(p[2][0])} {f(p[2][1])}A120 120 0 0 0 {f(p[3][0])} {f(p[3][1])}Z",[MGT,"#d9a08c","#efe0d0","#d9a08c","#efe0d0"][i],6)+T(n,*[u+v for u,v in zip(PA.pol(430,300,196,i*72),(0,11))],34,fill=CREAM if i==0 else INK)
    return b+text("I to V","fell",44,430,314,INK)
def k_bridge():
    L=["A","B","C","D","E","F"]; R=["","L","M","N","O","P"]; b=""; X=lambda i,s: 430+s*(i*62); Y=lambda i: 50+i*94
    b+="".join(seg(X(i,s),Y(i),X(i+1,s),Y(i+1),7) for i in range(5) for s in(-1,1))+arrow(X(5,-1)+50,Y(5),X(5,1)-50,Y(5),10,MGT,40)+arrow(X(5,1)-50,Y(5),X(5,-1)+50,Y(5),10,MGT,40)
    return b+"".join(dot(X(i,-1),Y(i),36,MGT if i in(0,) else CREAM,6)+T(L[i],X(i,-1),Y(i)+13,40,k="fell",fill=CREAM if i==0 else INK) for i in range(6))+"".join(dot(X(i,1),Y(i),36,CREAM,6)+T(R[i],X(i,1),Y(i)+13,40,k="fell") for i in range(1,6))+T("the bridge",430,Y(5)-26,36,k="felli")
def k_power():
    b=bust_(200,120,1.5,MGT)+"".join(arrow(200+dx*0.4,196,200+dx,330,9,INK,30) for dx in(-130,0,130))+"".join(bust_(200+dx,408,1.1,"#8d98a0",(SKIN,"#8a5a3c","#ecc5a0")[i]) for i,dx in enumerate((-130,0,130)))
    P=[PA.pol(650,270,150,i*90+45) for i in range(4)]; b+=dot(650,270,54,"#efe0d0",6)+T("the job",650,281,32)+"".join(arrow(*PA.pol(650,270,112,i*90+45),*PA.pol(650,270,64,i*90+45),8,INK,26) for i in range(4))+"".join(bust_(x,y+6,1.1,[MGT,"#8d98a0",PSY,ECO][i],(SKIN,"#8a5a3c","#ecc5a0","#d9b48c")[i]) for i,(x,y) in enumerate(P))
    return b+seg(420,40,420,480,3,INK,0.4)+text("power over","fell",48,200,544,INK)+text("power with","fell",48,650,544,INK)
def k_force():
    b=seg(430,40,430,500,10,INK)+T("where we are now",430,545,34)
    L=[(200,"a clear reason"),(150,"help to learn"),(240,"people had a say")]; R=[(190,"habit"),(230,"fear of loss"),(140,"old rules")]
    for i,(l,n) in enumerate(L): y=110+i*140; b+=arrow(416-l,y,416,y,30,MGT,60)+T(n,416-l*0.5-40,y-30,30)
    for i,(l,n) in enumerate(R): y=110+i*140; b+=arrow(444+l,y,444,y,30,"#8d867a",60)+T(n,444+l*0.5+40,y-30,30)
    return b+T("pushing",120,24,34,k="felli",fill=MU)+T("holding back",740,24,34,k="felli",fill=MU)
def k_pdsa():
    N=[("plan","guess what will happen"),("do","try it small"),("study","compare with the guess"),("act","keep, change or drop it")]
    b="".join(PA.arc_arrow(430,290,190,i*90+8,i*90+84,50,(MGT,"#c7563f","#8d867a",INK)[i],100) for i in range(4))+"".join(text(n,"fell",46,*[p+q for p,q in zip(PA.pol(430,290,84,45+i*90),(0,14))],INK) for i,(n,_) in enumerate(N))
    return b+T(N[0][1],716,96,30,maxw=250)+T(N[1][1],716,520,30)+T(N[2][1],142,520,30,maxw=280)+T(N[3][1],142,96,30,maxw=280)
def k_control():
    r=random.Random(6); X=lambda i:52+i*33; V=[r.gauss(0,0.95) for _ in range(19)]; V=[4.1 if i==13 else max(-2.4,min(2.4,v)) for i,v in enumerate(V)]; Y=lambda v:290-v*56
    b=rect(30,Y(3),640,Y(-3)-Y(3),"#efe0d0")+"".join(line(f"M30 {f(Y(v))}H670",3,INK,0.8,'stroke-dasharray="12 10"') for v in(3,-3))+seg(30,Y(0),670,Y(0),3,INK,0.6)+line("M"+"L".join(f"{X(i)} {f(Y(v))}" for i,v in enumerate(V)),4,INK)
    b+="".join(dot(X(i),Y(v),9 if i!=13 else 15,MGT if i==13 else CREAM,4) for i,v in enumerate(V))+"".join(T(t,684,Y(v)+10,30,"start",fill=MU) for t,v in(("upper limit",3),("average",0),("lower limit",-3)))
    return b+T("new: go and look",X(13)-30,Y(4.1)+10,34,"end")+T("ordinary variation: leave each point alone, improve the whole",430,546,31,maxw=800)+T("invented data",830,592,24,"end",k="felli",fill=MU)
def k_xy():
    d=lambda x,t,c,fg,L: shp(f"M{x-160} 520V150C{x-160} 0 {x+160} 0 {x+160} 150V520Z",c,8)+text(t,"fat",150,x,190,fg)+"".join(T(s,x,290+i*52,34,fill=fg,maxw=276) for i,s in enumerate(L))+dot(x+128,452,10,BRASS_L,4)
    return d(210,"X","#59626e",CREAM,("People dislike work.","So push, watch,","reward and punish."))+d(650,"Y",MGT,CREAM,("People seek work","worth doing.","So share the aim."))+T("what the manager assumes",430,584,34,k="felli",fill=MU)
def k_ladder():
    N=["body","safety","belonging","esteem","growing into yourself"]; b="".join(line(f"M{x} 580L{x2} 10",24,INK)+line(f"M{x} 580L{x2} 10",14,WOOD_L) for x,x2 in((190,230),(430,390)))
    for i,n in enumerate(N): y=520-i*112; k=(580-y)/570; xa,xb=190+40*k,430-40*k; b+=seg(xa,y,xb,y,24,INK)+seg(xa,y,xb,y,14,WOOD_L)+T(n,480,y+12,40,"start")
    return b+g(PA.inked(PA.person(top=PSY,bottom="#2a2f3b",style="bob",hair_="#4a2f1e",arms=(((9,-68),(10,-92)),((13,-70),(16,-96))))),"translate(306 408) scale(2.5)")
def tier(spans,x0,w,y0,dy,r):
    b=""; prev=[x0+w/2]; pts=[prev]; n=1
    for s_ in spans: n*=s_; pts.append([x0+w*(i+0.5)/n for i in range(n)])
    for j in range(1,len(pts)): k=len(pts[j])//len(pts[j-1]); b+="".join(seg(pts[j-1][i//k],y0+(j-1)*dy,x,y0+j*dy,2.6,INK,0.8) for i,x in enumerate(pts[j]))
    return b+"".join(dot(x,y0+j*dy,r if j<len(pts)-1 else r*0.5,MGT if j==0 else CREAM if j<len(pts)-1 else "#d9a08c",3.5) for j,P in enumerate(pts) for x in P)
def k_span(): return tier((2,2,2,2),10,400,60,96,16)+tier((5,5),450,400,60,192,16)+seg(430,30,430,480,3,INK,0.4)+text("five layers","fell",44,210,534,INK)+text("three layers","fell",44,650,534,INK)+T("each leads two",210,576,30,fill=MU)+T("each leads five",650,576,30,fill=MU)
def k_shapes():
    def mini(x,y,kind):
        P={0:(x,y)}; b=""
        if kind<2:
            C=[MGT,ECO,PSY]; 
            for i in range(3): xx=x+(i-1)*110; b+=seg(x,y,xx,y+70,4)+"".join(seg(xx,y+70,xx+(k-1)*34,y+128,3)+dot(xx+(k-1)*34,y+128,11,(C[i] if kind==0 else C[k]),3) for k in range(3))+dot(xx,y+70,16,CREAM,4)
            return b+dot(x,y,20,INK,4)
        if kind==2:
            for i in range(3): b+=seg(x-90,y+30+i*48,x+110,y+30+i*48,3)+seg(x-50+i*68,y-6,x-50+i*68,y+140,3)
            return b+"".join(dot(x-50+i*68,y+30+j*48,13,[MGT,ECO,PSY][i],3) for i in range(3) for j in range(3))+"".join(dot(x-50+i*68,y-10,15,CREAM,4) for i in range(3))+"".join(dot(x-106,y+30+j*48,15,CREAM,4) for j in range(3))
        Q=[PA.pol(x,y+62,84,i*60) for i in range(6)]; return "".join(seg(*Q[i],*Q[j],3,INK,0.7) for i,j in((0,1),(1,2),(2,3),(3,4),(4,5),(5,0),(0,3),(1,4),(2,5)))+"".join(dot(a,c,16,[MGT,ECO,PSY][i%3],4) for i,(a,c) in enumerate(Q))
    return "".join(mini(x,y,k)+text(n,"fell",38,x,y+196,INK) for k,(x,y,n) in enumerate(((210,30,"by skill"),(650,30,"by product"),(210,326,"matrix"),(650,326,"network"))))
def k_socio():
    A,B=ell(310,270,240,240),ell(550,270,240,240); return shp(A,MGT,0,"none",0.30)+shp(B,PSY,0,"none",0.28)+line(A,7)+line(B,7)+T("tools",190,250,42)+T("and tasks",190,300,42)+T("people and",670,250,42)+T("relations",670,300,42)+T("design",430,250,44,k="fell")+T("both at",430,298,44,k="fell")+T("once",430,346,44,k="fell")+T("change one alone and the other pays for it",430,580,34,k="felli",fill=MU)
def k_kanban():
    b="";  
    for i,(n,l) in enumerate((("to do",""),("doing","limit 3"),("done",""))): x=30+i*275; b+=shp(rr(x,60,250,440,8),"#efe0d0",5)+text(n,"fell",40,x+125,42,INK)+(T(l,x+125,490-6,30,fill=MU) if l else "")
    C=[(30,0,"#edc98a"),(30,1,"#edc98a"),(30,2,"#edc98a"),(30,3,"#edc98a"),(305,0,MGT),(305,1,MGT),(580,0,"#a9b89a"),(580,1,"#a9b89a"),(580,2,"#a9b89a")]
    return b+"".join(shp(rr(x+25,84+j*96,200,76,6),c,5)+line(f"M{x+45} {112+j*96}H{x+165}M{x+45} {136+j*96}H{x+125}",4,CREAM if c==MGT else INK,0.75) for x,j,c in C)+line(rr(330,276,200,76,6),5,INK,0.8,'stroke-dasharray="12 10"')+T("free place",430,324,30,k="felli")+arrow(262,314,322,314,12,INK,36)+T("a free place pulls the next card in",430,562,34,k="felli",fill=MU)
def k_little():
    b=shp(rr(230,120,400,250,10),"#efe0d0",6)+"".join(g(PA.inked(PA.person(top=[MGT,ECO,PSY,GREEN,"#7a5a86","#5d7f86"][i%6],bottom="#2a2f3b",body="skirt" if i%3==1 else "trousers",style=("short","bob","curly","bun")[i%4],skin=(SKIN,"#8a5a3c","#ecc5a0")[i%3]),1.4),f"translate({272+(i%6)*63} {232+(i//6)*122}) scale(0.94)") for i in range(12))
    b+=arrow(60,245,212,245,16,INK,46)+arrow(650,245,802,245,16,INK,46)+T("3 arrive",128,200,34)+T("each minute",128,300,30,fill=MU)+T("3 leave",722,200,34)+T("each minute",722,300,30,fill=MU)+T("each stays 4 minutes",430,92,36)
    return b+text("12 inside = 3 a minute x 4 minutes","fell",46,430,470,INK,maxw=820)+T("Want fewer people waiting? Shorten the stay, or let fewer in.",430,540,32,k="felli",fill=MU,maxw=820)
def k_porter():
    N=[(430,70,"new entrants"),(430,510,"substitutes"),(130,290,"suppliers"),(730,290,"buyers")]; b=arrow(430,110,430,214,16,MGT,44)+arrow(430,470,430,366,16,MGT,44)+arrow(246,290,300,290,16,MGT,40)+arrow(614,290,560,290,16,MGT,40)
    return b+bx(430,290,240,140,"",MGT)+T("rivals in",430,284,38,fill=CREAM)+T("the trade",430,326,38,fill=CREAM)+"".join(bx(x,y,230,80,n,CREAM,34) for x,y,n in N)
def k_ansoff():
    b=""; N=[["sell more of it","new products"],["new places","diversify"]]; C=[["#efe0d0","#dfa898"],["#dfa898",MGT]]
    for j in range(2):
        for i in range(2): b+=shp(rr(200+i*300,70+j*220,290,210,6),C[j][i],5)+T(N[j][i],345+i*300,186+j*220,38,fill=CREAM if i*j else INK,maxw=262)
    return b+T("today's products",345,48,32)+T("new products",645,48,32)+T("today's",110,160,32)+T("customers",110,198,32)+T("new",110,380,32)+T("customers",110,418,32)+arrow(210,556,780,556,8,INK,34)+T("more that is unknown, more risk",495,540,30,k="felli",fill=MU)
def k_safety():
    N=[["comfort","learning"],["apathy","anxiety"]]; C=[["#c9d6e4",PSY],["#e9dfc8","#dfa898"]]; b=""
    for j in range(2):
        for i in range(2): b+=shp(rr(190+i*310,30+j*232,300,222,6),C[j][i],5)+text(N[j][i],"fell",50,340+i*310,158+j*232,CREAM if (i,j)==(1,0) else INK)
    return b+arrow(172,488,172,30,7,INK,32)+arrow(190,506,806,506,7,INK,32)+T("standards",498,556,36)+T("safe to",82,240,34)+T("speak up",82,280,34)
def k_satis():
    H=[120,210,170,330,290,410,250,360]; X=lambda i:90+i*92; b=line("M60 290H810",5,INK,1,'stroke-dasharray="16 10"')+T("good enough",64,272,34,"start")
    for i,h in enumerate(H): d=rr(X(i)-26,510-h*0.94,52,h*0.94,4); b+=(shp(d,"#c9bda0",4) if i<3 else shp(d,PSY,5) if i==3 else line(d,3.5,INK,0.5,'stroke-dasharray="9 8"'))
    return b+seg(50,510,820,510,5)+T("tried in order",196,560,32,fill=MU)+T("stop",X(3),560,38,k="fell")+T("never looked at",X(5)+46,560,32,fill=MU)
def k_pins():
    pin=lambda x,y,c=INK: seg(x,y,x,y+26,3.4,c)+circle(x,y,4.6,c); b=pin(120,210,ECO)+T("working alone",120,320,36)+T("20 pins a day",120,364,32,fill=MU)+T("at the very most",120,402,28,fill=MU)+seg(256,40,256,500,3,INK,0.4)
    return b+"".join(pin(300+(i%24)*22.6,56+(i//24)*38,ECO) for i in range(240))+T("working as ten",560,484,36)+T("4,800 pins a day each",560,528,32,fill=MU)+T("one mark = 20 pins",430,588,28,k="felli",fill=MU)
def k_glasses():
    V=[330,205,125,72,38]; b="".join(rect(96+i*150,440-h,64,h,ECO,4)+line(rr(96+i*150,440-h,64,h,4),4)+glassw(128+i*150,560,0.62) for i,h in enumerate(V)); return b+seg(60,440,820,440,5)+"".join(T(t,128+i*150,440-V[i]-18,30) for i,t in enumerate(("I was thirsty","welcome","pleasant","no, thanks","please stop")))+T("shape only",820,26,26,"end",k="felli",fill=MU)
def k_ricardo():
    D=[("England",(100,120)),("Portugal",(90,80))]; b=""; X=lambda v:250+v*4.4
    for j,(n,(c,w)) in enumerate(D):
        y=64+j*214; b+=text(n,"fell",46,20,y+72,INK,0.01,"start"); keep=0 if j==0 else 1
        for k,(lab,v) in enumerate((("cloth",c),("wine",w))): yy=y+k*76; b+=rect(X(0),yy,v*4.4,54,ECO if k==keep else "#e6d3a0",4)+line(rr(X(0),yy,v*4.4,54,4),4)+T(f"{lab}, {v}",X(0)+18,yy+38,34,"start",fill=CREAM if k==keep else INK)+(T("makes this",X(v)+14,yy+37,28,"start",k="felli",fill=MU) if k==keep else "")
    return b+seg(X(0),40,X(0),440,5)+T("people working for a year",X(60),478,30,fill=MU)+T("Each making both: 390 people. Each making one and trading: 360.",430,556,33,maxw=850)
def k_prison():
    b=""; C=[[("1","1"),("3","0")],[("0","3"),("2","2")]]
    for j in range(2):
        for i in range(2): x,y=250+i*290,110+j*210; same=i and j; b+=shp(rr(x,y,280,200,6),"#e6d3a0" if not same else ECO,5)+line(f"M{x} {y+200}L{x+280} {y}",3,INK,0.5)+T(C[j][i][0],x+80,y+90,70,k="fell")+T(C[j][i][1],x+204,y+168,70,k="fell",fill=INK)
    return b+T("B keeps quiet",390,88,34)+T("B talks",680,88,34)+T("A keeps",118,204,34)+T("quiet",118,244,34)+T("A talks",118,424,34)+T("years in prison: A upper left, B lower right",430,580,32,k="felli",fill=MU)+T("each alone does better by talking",535,42,32,k="felli",fill=MU)
def k_value():
    X=lambda v:430+v*3.5; Y=lambda u:240-u*4.0; G=[(x,x**0.88) for x in range(0,101,4)]; L=[(-x,-2.25*x**0.88) for x in range(0,57,2)]
    b=seg(60,240,810,240,4)+seg(430,40,430,560,4)+path("M"+"L".join(f"{f(X(a))} {f(Y(u*0.8))}" for a,u in L[::-1]+G[1:]),"none",PSY,9)+T("gain",800,280,34,"end")+T("loss",70,226,34,"start")+T("feels good",446,62,32,"start",fill=MU)+T("feels bad",446,556,32,"start",fill=MU)
    for v,u in((40,40**0.88*0.8),(-40,-2.25*40**0.88*0.8)): b+=line(f"M{f(X(v))} 240V{f(Y(u))}H430",3.5,INK,0.7,'stroke-dasharray="8 8"')+dot(X(v),Y(u),11,CREAM,5)
    return b+T("win 40",X(40)+18,Y(20.6)+34,30,"start")+T("lose 40",X(-40)-16,Y(-34),30,"end")+T("about twice as strong",X(-40)-16,Y(-44),30,"end",fill=MU)
def car(x,y,s,c,op=1): return g(shp("M-70 0C-74 -26 -66 -34 -44 -36L-26 -62H24L48 -36C68 -34 76 -26 72 0Z",c,5)+shp("M-18 -54H-2V-38H-30ZM6 -54H20L34 -38H6Z","#dfeef0",3)+dot(-40,0,15,INK,3)+dot(42,0,15,INK,3)+dot(-40,0,6,STEEL,2)+dot(42,0,6,STEEL,2),f"translate({f(x)} {f(y)}) scale({f2(s)})",f'opacity="{op}"')
def k_lemons():
    b=""; Rw=[("fair mix",6,3),("best ones leave",4,3),("only lemons left",0,3)]
    for j,(n,gd,bd) in enumerate(Rw):
        y=130+j*180; b+=T(n,20,y-20,34,"start",maxw=210)+"".join(car(300+i*62*1.0+(i*2),y-10,0.42,GREEN) if i<gd else car(300+i*64,y-10,0.42,"#cfc4a8",0.35) for i in range(6))+"".join(car(300+(6+i)*64,y-10,0.42,LEMON) for i in range(bd))+seg(20,y+30,840,y+30,2.5,INK,0.4)+(arrow(150,y+46,150,y+100,8,INK,28) if j<2 else "")
    return b+car(120,574,0.42,GREEN)+T("good car",170,582,30,"start")+car(400,574,0.42,LEMON)+T("bad car: only the seller knows",450,582,30,"start")
def k_commons():
    N=["clear limits","rules that fit the place","users help make the rules","users watch each other","small penalties first","quick ways to settle rows","the right to organise","groups nested in groups"]; b=""
    for i,n in enumerate(N): x,y=20+(i%2)*424,40+(i//2)*140; b+=dot(x+42,y+40,38,ECO,5)+text(str(i+1),"fell",44,x+42,y+55,CREAM); t,_=wraptext(n,"fellr",36,x+98,y+(52 if twidth(n,"fellr",36)<310 else 32),INK,310,1.1,"start"); b+=t
    return b
def k_coase():
    P=[PA.pol(250,270,120,i*72) for i in range(5)]; b=shp(rr(50,80,400,380,26),"#e6d3a0",7)+"".join(seg(250,270,*p,5) for p in P)+"".join(dot(*p,26,CREAM,5) for p in P)+dot(250,270,34,MGT,5)+T("inside: ask",250,506,38)+T("outside: buy",680,506,38)
    Q=[(560,140),(800,110),(620,290),(810,300),(690,410)]; return b+"".join(line(f"M{Q[i][0]} {Q[i][1]}L{Q[j][0]} {Q[j][1]}",4,INK,0.7,'stroke-dasharray="4 14"') for i,j in((0,1),(0,2),(1,3),(2,3),(2,4),(3,4),(1,2)))+"".join(dot(*p,26,CREAM,5)+coin(p[0]+24,p[1]-22,13,BRASS_L,"",3) for p in Q)+arrow(462,240,528,240,10,INK,30)+arrow(528,300,462,300,10,INK,30)
def k_forget():
    X=lambda t:90+t*23; Y=lambda v:470-v*400; F=lambda t:0.17+0.83*math.exp(-(t/2.6)**0.62)
    return seg(90,40,90,470,5)+seg(90,470,820,470,5)+path("M"+"L".join(f"{f(X(t))} {f(Y(F(t)))}" for t in[i*0.1 for i in range(20)]+[2+i*0.5 for i in range(59)]),"none",PSY,10)+T("what is kept",112,50,34,"start")+T("time since learning",812,512,34,"end")+T("most is lost early",290,170,38,"start",k="felli")+arrow(284,176,160,216,6,INK,26)+T("then the loss slows down",400,340,38,"start",k="felli")+T("shape only",820,566,26,"end",k="felli",fill=MU)
def k_fechner():
    b=""; n=[1,2,4,8,16]
    for i,k in enumerate(n):
        x=90+i*170; h=70*(i+1); b+=rect(x-56,500-h,112,h,PSY,4)+line(rr(x-56,500-h,112,h,4),4)
        for q in range(k): cx,cy=x+(q%4-(min(k,4)-1)/2)*22,500-h-18-(q//4)*32; b+=rect(cx-4,cy-14,8,18,CREAM)+line(f"M{cx-4} {cy-14}h8v18h-8z",2)+circle(cx,cy-20,4.6,"#f0862e",1,f'stroke="{INK}" stroke-width="1.5"')
        b+=T(str(k),x,540,38)
    return b+seg(20,500,840,500,5)+T("candles in the room",430,584,34,fill=MU)+T("how bright it feels",24,150,34,"start",fill=MU)
def k_muller():
    a,c=200,660; return line(f"M{a} 150H{c}M{a+60} 100L{a} 150L{a+60} 200M{c-60} 100L{c} 150L{c-60} 200",11)+line(f"M{a} 380H{c}M{a-60} 330L{a} 380L{a-60} 430M{c+60} 330L{c} 380L{c+60} 430",11)+"".join(line(f"M{x} 40V500",4,PSY,1,'stroke-dasharray="10 12"') for x in(a,c))+T("the same length",430,548,40,k="felli")
def k_anchor():
    X=lambda v:70+v*7.2; b=seg(X(0),420,X(100),420,5)+"".join(seg(X(v),420,X(v),434,4)+T(f"{v}%" if v else "0",X(v),474,30,fill=MU) for v in range(0,101,20))
    for y,s_,e,c in((330,65,45,PSY),(200,10,25,ECO)): b+=arrow(X(s_),y,X(e)+(16 if e<s_ else -16),y,9,INK,32)+g(dot(0,0,34,CREAM,5)+text(str(s_),"slab",30,0,11,INK),f"translate({f(X(s_))} {y})")+dot(X(e),y,16,c,5)+line(f"M{f(X(e))} {y+18}V420",3,INK,0.4,'stroke-dasharray="6 8"')+T(f"middle guess {e}%",X(e)+(26 if e>s_ else -26),y-36,32,"start" if e>s_ else "mid")
    return b+T("the wheel's number",X(10)-40,120,32,"start",fill=MU)+line(f"M{f(X(10))} 132V162",3,INK,0.6)+T("African share of United Nations members, guessed after a spin",430,540,31,fill=MU,maxw=840)
def k_chunks():
    b=T("hard to hold",430,60,36,k="felli",fill=MU)+"".join(shp(rr(18+i*69,86,62,84,6),CREAM,4)+T(c,49+i*69,146,56,k="fell") for i,c in enumerate("177618671911"))+arrow(430,200,430,268,12,INK,40)+T("easy to hold",430,320,36,k="felli",fill=MU)
    return b+"".join(shp(rr(30+i*276,348,248,110,8),PSY,5)+T(c,154+i*276,426,78,k="fell",fill=CREAM) for i,c in enumerate(("1776","1867","1911")))+T("twelve digits, or three dates from this book",430,540,34,fill=MU)
def k_asch():
    H=[150,250,190]; b=shp(rr(105,20,190,330,6),CREAM,5)+seg(200,330,200,80,9)+shp(rr(355,20,400,330,6),CREAM,5)+"".join(seg(435+i*120,300,435+i*120,300-h,9)+T("ABC"[i],435+i*120,338,30) for i,h in enumerate(H))
    return b+"".join(bust_(124+i*102,484,1.0,"#8d98a0" if i<6 else PSY,(SKIN,"#ecc5a0","#d9b48c","#8a5a3c")[i%4])+T("A" if i<6 else "?",124+i*102,408,44,k="fell") for i in range(7))+T("Six say A. You can see it is B.",430,584,38,k="felli")
M_,E_,P_="management","economics","psychology"
CARDS=[("silent-monitor",(M_,),"The silent monitor","Robert Owen, New Lanark mills, early 1800s",k_monitor,"A block hung beside each worker. The colour turned outward showed yesterday's conduct to everyone who passed."),
("tree-of-1855",(M_,),"The chart that grew upward","D. C. McCallum and G. H. Henshaw, 1855",k_chart1855,"An early organisation chart, drawn for the Erie Railroad. The most senior people stand at the bottom."),
("gantt-chart",(M_,),"The bar chart of time","K. Adamiecki, 1896; H. Gantt, about 1910 to 1915",k_gantt,"Work laid along a calendar, so anyone can see what is late. Adamiecki drew one first; Gantt published in English."),
("motion-study",(M_,P_),"Eighteen motions, then five","Frank Gilbreth's bricklayers, told by Taylor, 1911",k_motion,"Better tools and a raised shelf removed the stooping. The open question: who keeps the time that was saved?"),
("five-functions",(M_,),"What a manager does","Henri Fayol, 1916",k_fayol5,"Five kinds of work, whatever the business. Fayol called his fourteen principles flexible, not rigid."),
("fayols-bridge",(M_,),"The bridge across","Henri Fayol, 1916",k_bridge,"Going up to A and down again takes ten steps. If both bosses agree, F and P may talk directly."),
("power-with",(M_,P_),"Power over, power with","Mary Parker Follett, 1920s",k_power,"Orders can come from the situation itself. People who study it together need less commanding."),
("force-field",(M_,P_),"What holds a habit in place","Kurt Lewin, 1940s",k_force,"Pushing harder adds strain. Lewin's advice was to take away what holds people back."),
("plan-do-study-act",(M_,),"Plan, do, study, act","W. Shewhart; W. E. Deming, from 1950",k_pdsa,"Improvement as a small experiment. Deming insisted on study: compare the result with what you predicted."),
("control-chart",(M_,),"Noise or news?","Walter Shewhart, 1924",k_control,"Some variation belongs to the system. Blaming a person for it makes things worse."),
("theory-x-theory-y",(M_,P_),"Two doors, two beliefs","Douglas McGregor, 1960",k_xy,"These are assumptions, not styles. McGregor warned that people often become what their manager expects."),
("needs-ladder",(P_,M_),"The needs, without a pyramid","Abraham Maslow, 1943",k_ladder,"Maslow never drew the famous pyramid. On a ladder you can stand on more than one rung at a time."),
("span-of-control",(M_,),"Tall or flat","31 people, arranged twice",k_span,"The same 31 people. Fewer layers carry news faster, but each leader has more people to know."),
("four-shapes",(M_,),"Four shapes of an organisation","Colour shows a person's skill",k_shapes,"Every shape helps some conversations and hinders others. None is best for all work."),
("people-and-machines",(M_,P_),"People and machines, together","Eric Trist and Ken Bamforth, 1951",k_socio,"New coal-cutting methods broke up close teams, and output and spirits suffered."),
("pull-not-push",(M_,),"Pull, do not push","Taiichi Ohno and Toyota, from the 1950s",k_kanban,"Start new work only when a place is free. The idea was borrowed from supermarket shelves."),
("littles-law",(M_,),"The law of the queue","John Little's proof, 1961",k_little,"Number inside = arrival rate x time inside. It holds for shops, hospitals and in-trays."),
("five-forces",(M_,E_),"Five forces on a business","Michael Porter, 1979",k_porter,"Profit depends on more than rivals. Suppliers, buyers, newcomers and substitutes all want a share."),
("growth-choices",(M_,E_),"Four ways to grow","Igor Ansoff, 1957",k_ansoff,"The further you move from what you know, the more you must learn at once."),
("make-or-buy",(E_,M_),"Why are there firms at all?","Ronald Coase, 1937",k_coase,"Using a market has costs too: searching, bargaining, checking. A firm grows until asking costs as much as buying."),
("safe-to-speak",(P_,M_),"Safe to speak, hard to please","Amy Edmondson, 1999 and 2018",k_safety,"Safety is not softness. Teams learn when people can admit mistakes and the standard stays high."),
("good-enough",(P_,E_,M_),"Stop at good enough","Herbert Simon, from 1947",k_satis,"Nobody can compare everything. We search until something passes the mark, and then we stop."),
("pin-factory",(E_,M_),"The pin factory","Adam Smith, 1776",k_pins,"Ten people sharing the steps made 48,000 pins a day. Smith also warned what one simple task does to a mind."),
("one-more-glass",(E_,P_),"One more glass","Menger and Jevons, 1871; Walras, 1874",k_glasses,"Price follows the next glass, not all the water in the world. The next one is always worth a little less."),
("cloth-and-wine",(E_,),"Cloth and wine","David Ricardo, 1817",k_ricardo,"Portugal is better at both, and still gains by trading. What counts is what you give up."),
("two-prisoners",(E_,P_),"Two prisoners","Flood and Dresher at RAND, 1950",k_prison,"Each choice is sensible alone, and together they are worse off. Repeated meetings can change the answer."),
("losses-loom",(P_,E_),"Losses weigh more","Kahneman and Tversky, 1979",k_value,"Losing hurts about twice as much as winning pleases. A 2024 review of 607 estimates still finds that."),
("market-for-lemons",(E_,),"The market for lemons","George Akerlof, 1970",k_lemons,"If buyers cannot tell good from bad, they pay a middling price, and owners of good cars go home."),
("sharing-a-commons",(E_,M_),"How to share a pasture","Elinor Ostrom, 1990",k_commons,"Shared land is not doomed. Commons that lasted tended to share these eight things."),
("forgetting-curve",(P_,),"The forgetting curve","Hermann Ebbinghaus, 1885",k_forget,"He tested one person: himself. A 2015 repeat, also with one person, found much the same shape."),
("equal-steps",(P_,),"Equal steps, growing cost","Gustav Fechner, 1860",k_fechner,"To feel one step brighter, the light must be multiplied, not added to. A first ruler for the mind."),
("the-two-lines",(P_,),"The eye decides first","Franz Müller-Lyer, 1889",k_muller,"Measure them and they are equal. Knowing that does not make them look equal."),
("the-anchor",(P_,E_),"The number that pulls","Amos Tversky and Daniel Kahneman, 1974",k_anchor,"A wheel stopped at 10 or 65. The number meant nothing, and it still pulled people's guesses."),
("chunks",(P_,),"Pack it into chunks","George Miller, 1956",k_chunks,"Miller's seven was a loose figure. Later work puts the limit nearer four chunks, and meaning makes chunks bigger."),
("the-group-says-a",(P_,),"The group says A","Solomon Asch, 1951",k_asch,"On about a third of the trick rounds, people agreed with the group. A quarter of them never did.")]
# =============== ELEMENTS, transparent, 1000 x 1000 ===============
def C5(b,s,x=500,y=500): return lambda: g(b() if callable(b) else b,f"translate({f(x)} {f(y)}) scale({f2(s)})")
def P5(extra="",ey=lambda: "",**k): return lambda: g(PA.inked(PA.person(**k)),"translate(480 950) scale(8.7)")+ey()
def at(x,y): return 480+x*8.7,950+y*8.7                                                                         # a point of the 100-unit figure in the 1000 box
def holding(b,x,y,s,r_=0): X,Y=at(x,y); return lambda: g(b() if callable(b) else b,f"translate({f(X)} {f(Y)}) rotate({r_}) scale({f2(s)})")
CLIP=lambda: shp(rr(-46,-60,92,120,5),WOOD,5)+rect(-36,-48,72,100,CREAM)+"".join(line(f"M-28 {-34+i*14}H{(20,6,26,14,24,10)[i]}",3,INK,0.7) for i in range(6))+shp(rr(-16,-68,32,16,3),STEEL,4)
TABLET=lambda: shp(rr(-40,-52,80,104,6),WOOD,5)+rect(-30,-42,60,84,"#2a1f18")+"".join(line(f"M-22 {-30+i*15}H{(18,10,20,6,14)[i]}",3,"#e8d6a8") for i in range(5))
LANTERN=lambda: glow(0,0,130,"#ffe9a8",0.6)+line("M0 -60C-24 -60 -24 -40 -20 -34H20C24 -40 24 -60 0 -60",5)+shp("M-24 -34H24L30 34H-30Z","#ffe9a8",6)+shp(rr(-32,34,64,14,3),BRASS,5)+shp("M0 22C-14 10 -8 -8 0 -22C8 -8 14 10 0 22Z","#f0862e",3)+line("M-10 -34L-13 34M10 -34L13 34",3)
SPADE=lambda: line("M-20 -90L30 130",9,INK)+line("M-20 -90L30 130",5,WOOD_L)+shp("M-42 -94C-40 -140 -10 -150 0 -146C8 -130 2 -104 -4 -90Z",STEEL,5)
A_=lambda a,b: (((9,-63),a),((13,-62),b))
PEOPLE=[("steward","A householder of the 4th century BCE with a writing tablet",P5(ey=holding(TABLET,20,-58,3.0,8),top=MGT,body="robe",style="curly",hair_="#3a2a20",arms=A_((18,-60),(20,-52)))),
("weaver","A weaver with a spindle",P5(ey=holding(lambda: seg(0,-30,0,40,5)+shp("M-14 0C-14 -26 14 -26 14 0C14 22 -14 22 -14 0Z","#b9492f",4)+dot(0,40,12,CLAY,4),24,-60,2.6),top="#e9dfc8",body="robe",style="bun",hair_="#4a2f1e",arms=A_((16,-66),(24,-70)))),
("pin-maker","A pin-maker of 1776 with a coil of wire",P5(ey=holding(lambda: line(ell(0,0,26,26),12,INK)+line(ell(0,0,26,26),7,STEEL_L)+line("M26 0L60 -20",4,STEEL),25,-54,2.8),top="#5d7f86",bottom="#4a4038",apron=LINEN,hat_="cap",hatc="#3a3a40",arms=A_((20,-56),(24,-54)))),
("mill-worker","A mill worker with a bobbin",P5(ey=holding(lambda: shp("M-10 -34H10V34H-10Z","#f3ecd9",4)+shp("M-18 -42H18V-34H-18ZM-18 34H18V42H-18Z",WOOD_L,4),25,-60,2.4,20),top="#6f7f86",bottom="#3f4a55",body="skirt",hat_="scarf",hatc="#b9ad98",style="bun",apron=LINEN,arms=A_((18,-56),(24,-58)))),
("laboratory-observer","An observer of the 1880s with a clock",P5(ey=holding(lambda: PA.dial(0,0,34,70,70,4,False),25,-62,2.6),top="#6b5a4a",bottom="#2a211d",collar=CREAM,hair_="#5a3a24",style="curly",arms=(((-13,-60),(-10,-48)),((13,-66),(23,-64))))),
("bricklayer","A bricklayer, lamps on both hands for a motion picture",P5(ey=lambda: "".join(glow(*at(x,y),110,"#ffe08a",0.8)+circle(*at(x,y),28,"#fff3c8",1,f'stroke="{INK}" stroke-width="6"') for x,y in((-26,-72),(28,-72))),top=ECO,bottom="#3f4a55",hat_="cap",hatc="#5a4634",skin="#d9a87c",arms=(((-10,-64),(-26,-70)),((14,-70),(28,-72))))),
("time-study-man","An observer of 1911 with a stopwatch and clipboard",P5(ey=lambda: holding(CLIP,18,-50,2.5,8)()+g(PA.dial(0,0,30,132,132,4,False),"translate(720 230) scale(2.8)"),top="#6f7f86",bottom="#20262f",hat_="bowler",hatc="#0f1218",collar=CREAM,arms=(((8,-62),(18,-56)),((14,-70),(26,-78))))),
("clerk-at-desk","A clerk at a desk with a lamp",lambda: g(PA.inked(PA.person(seat=True,top="#6b5a4a",bottom=INK,style="bob",hair_="#6b4226",collar=CREAM,arms=(((8,-62),(20,-60)),((12,-60),(24,-56))))),"translate(260 900) scale(6.6)")+desk(550,900,4.6)),
("relay-assembler","An assembler of the late 1920s with a small relay",P5(ey=holding(lambda: shp(rr(-34,-15,68,30,3),"#59626e",4)+dot(-16,-20,9,BRASS_L,3)+dot(12,-20,9,COPPER,3)+line("M-16 -20C-8 -44 4 -44 12 -20",3),26,-60,2.6),top=GREEN,bottom="#17302a",body="skirt",style="bob",hair_="#17110f",skin="#d9b48c",collar=CREAM,arms=A_((20,-58),(24,-58)))),
("waiting-in-the-rain","Somebody in a queue under an umbrella",P5(ey=lambda: umbrella(545,270,3.1,"#7c2f45"),top="#4d5a55",bottom="#22262e",body="skirt",style="bob",lean=10,arms=(((-12,-60),(-9,-46)),((12,-62),(9,-66))))),
("road-worker","A worker of the 1930s with a shovel",P5(ey=holding(SPADE,25,-60,2.9,12),top="#8a6a3a",bottom="#3f4a55",hat_="cap",hatc="#3a3a40",arms=A_((20,-60),(26,-60)))),
("lantern-carrier","A chooser with a lantern",P5(ey=holding(LANTERN,25,-64,2.6),top=PSY,bottom="#20262f",collar=CREAM,hair_="#4a2f1e",arms=(((-12,-60),(-9,-46)),((13,-72),(24,-78))))),
("cord-puller","A line worker who stops the line",P5(ey=lambda: line("M0 90H1000",14,INK)+line("M0 90H1000",7,MGT)+line(f"M{f(at(15,-96)[0])} 90V120",12,MGT)+dot(at(15,-96)[0],116,24,MGT,6),top="#5d7f86",bottom="#3f4a55",hat_="cap",hatc="#2f4a52",skin="#b98a62",arms=(((8,-62),(18,-54)),((11,-84),(15,-95))))),
("stallholder","A stallholder with two coins, one gained, one lost",P5(ey=lambda: coin(*at(27,-82),58,BRASS_L,"",8)+coin(*at(-24,-52),58,"#22252c","",8),top=MGT,bottom="#22262e",hat_="top",hatc=INK,collar=CREAM,arms=(((-13,-62),(-20,-54)),((13,-68),(25,-78))))),
("farmer","A farmer from a shared irrigation scheme",P5(top=GREEN,bottom="#5a4634",body="skirt",hat_="scarf",hatc=ECO,skin="#6b4226",hair_="#17110f",arms=A_((18,-56),(24,-72)))),
("i-was-wrong","A colleague with a hand up: I got that wrong",P5(ey=lambda: bubble(196,100,372,116,"I got that wrong.",CREAM,"felli",50,1),top=PSY,bottom="#2a2f3b",style="curly",hair_="#17110f",skin="#8a5a3c",collar=CREAM,arms=(((-12,-60),(-9,-46)),((13,-66),(17,-90)))))]
def punchcard():
    r=random.Random(3); return shp("M80 300L160 240H920V760H80Z","#ead9a8",10)+"".join(rect(140+i*38,320+j*42,16,26,INK if r.random()<0.22 else "#c9b27a",2,1 if r.random()<0.9 else 0.6) for i in range(20) for j in range(10))+text("DO NOT FOLD","fell",40,560,296,MGT)
def timeclock(): return shp(rr(240,90,520,820,30),WOOD,12)+hat(rr(240,90,520,820,30),88,24,4,INK,0.2)+PA.dial(500,340,190,130,None,10,False,INK)+"".join(seg(*PA.pol(500,340,132,i*30),*PA.pol(500,340,158,i*30),10) for i in range(12))+line("M500 340L420 300",14)+shp(rr(330,600,340,90,8),BRASS,8)+text("IN  OUT","slab",50,500,664,INK)+shp(rr(380,720,240,60,6),INK,6)+g(shp(rr(-90,-40,180,150,6),CREAM,6)+"".join(line(f"M-70 {i*26}H70",4,INK,0.5) for i in range(4)),"translate(500 790)")
def abacus():
    b=shp("M90 200H910V800H90ZM140 250V750H860V250Z",WOOD,12,INK,1,'fill-rule="evenodd"'); r=random.Random(4)
    for j in range(5):
        y=310+j*95; b+=seg(140,y,860,y,8,STEEL_D); k=r.randint(2,7)
        for i in range(10): x=172+i*50 if i<k else 860-(9-i)*50-32; b+=shp(ell(x,y,21,34),[MGT,ECO,PSY,GREEN,"#7a5a86"][j],5)
    return b
def ledger():
    b=shp("M500 300C400 240 200 240 80 280V800C200 760 400 760 500 820C600 760 800 760 920 800V280C800 240 600 240 500 300Z",CREAM,11)+seg(500,300,500,820,8)
    for i in range(7): y=360+i*58; b+=line(f"M130 {y-8}C220 {y-26} 380 {y-26} 460 {y+4}",4,INK,0.5)+line(f"M540 {y+4}C620 {y-26} 780 {y-26} 870 {y-8}",4,INK,0.5)
    return b+line("M360 280V776M790 262V770",5,MGT,0.8)+text("in","fell",60,220,330,INK)+text("out","fell",60,660,330,INK)+shp("M470 830L530 830L530 930L500 900L470 930Z",MGT,6)
def inkblot():
    r=random.Random(21); P=[(500,140)]+[(500+ (90+150*abs(math.sin(i*0.9)))*(0.8+0.5*r.random()),190+i*58) for i in range(11)]+[(500,860)]; Q=[(1000-x,y) for x,y in P[::-1][1:-1]]
    sp=[(r.uniform(560,820),r.uniform(180,840),r.uniform(6,26)) for _ in range(12)]; return shp(rr(90,60,820,880,8),"#f7f3e6",9)+path(smooth(P+Q,True,0.9),"#2a2438")+"".join(circle(x,y,q,"#2a2438")+circle(1000-x,y,q,"#2a2438") for x,y,q in sp)+path(ell(430,430,26,40),"#f7f3e6")+path(ell(570,430,26,40),"#f7f3e6")
def metronome(): return shp("M380 120H620L780 880H220Z",WOOD,12)+hat("M560 120H620L780 880H640Z",70,14,4,INK,0.4)+shp("M420 210H580L650 640H350Z",CREAM,8)+"".join(seg(490,260+i*40,510 if i%2 else 530,260+i*40,5) for i in range(9))+line("M500 700L640 160",16)+line("M500 700L640 160",7,STEEL_L)+shp("M560 330L650 350L634 420L540 398Z",BRASS,7)+shp(rr(200,860,600,60,8),WOOD_D,9)+dot(500,740,24,BRASS,6)
def coinstack(): return "".join(shp(f"M{x-110} {y}V{y+44}A110 36 0 0 0 {x+110} {y+44}V{y}Z",BRASS,7)+f'<ellipse cx="{x}" cy="{y}" rx="110" ry="36" fill="{BRASS_L}" stroke="{INK}" stroke-width="7"/>' for x,n in((230,3),(500,6),(770,10)) for y in range(820,820-n*56,-56))
def lemon(): return shp("M120 520C130 480 170 480 200 440C290 300 520 230 700 330C770 370 810 440 850 460C890 470 910 510 880 540C850 560 820 580 780 640C680 780 420 800 280 690C220 640 180 570 150 560C120 550 112 540 120 520Z",LEMON,12)+hat("M850 460C890 470 910 510 880 540C850 560 820 580 780 640C680 780 420 800 280 690C520 740 720 680 850 460Z",30,16,4,"#8a6a10",0.7)+"".join(circle(x,y,6,"#c29a1e") for x,y in((360,420),(450,360),(560,380),(640,440),(420,520),(520,480),(600,540),(330,560)))+path("M300 430C380 340 500 310 600 330",stroke="#fff6c4",w=16,op=0.9)+shp("M690 330C700 250 780 200 860 210C850 290 780 350 700 340Z",MOSS,9)
def beehive(): return "".join(shp(rr(500-w/2,y,w,104,50),"#d9a441",9)+hat(rr(500-w/2,y,w,104,50),70,22,4,"#7a4a10",0.6) for w,y in((300,140),(460,226),(580,312),(660,398),(700,484),(700,570),(660,656)))+shp(ell(500,650,70,80),INK,8)+shp(rr(120,750,760,60,8),WOOD,9)+"".join(g(shp(ell(0,0,26,16),GAS,4)+line("M-6 -14V14M8 -14V14",6)+shp(ell(-4,-22,12,18),"#e6f0f4",3)+shp(ell(12,-22,12,18),"#e6f0f4",3),f"translate({x} {y}) rotate({a}) scale(1.6)") for x,y,a in((170,240,-20),(850,330,24),(820,600,-10),(180,560,18)))
def spool(c): return lambda: shp(rr(270,150,460,90,20),WOOD_L,10)+shp("M330 240H670V760H330Z",c,10)+"".join(line(f"M330 {262+i*34}C440 {282+i*34} 560 {282+i*34} 670 {258+i*34}",6,INK,0.35) for i in range(15))+shp(rr(270,760,460,90,20),WOOD_L,10)+path("M670 700C820 700 780 560 880 560S940 700 990 690","none",INK,22)+path("M670 700C820 700 780 560 880 560S940 700 990 690","none",c,11)
def knot(): return g(threads("all",1200,(400,500,600),52),"translate(-100 0)")
def threadtree(): return olive(500,560,1.42,6)+"".join(line(d_,30,INK)+line(d_,18,c) for d_,c in(("M480 556C420 660 340 720 150 760",MGT),("M500 556C500 680 480 780 460 940",ECO),("M522 556C600 660 700 700 860 740",PSY)))
def whiteboard(): return shp(rr(80,150,840,560,10),CREAM,12)+"".join(text(t,"fell",50,220+i*280,222,INK) for i,t in enumerate(("to do","doing","done")))+seg(360,170,360,690,5)+seg(640,170,640,690,5)+"".join(shp(rr(x,y,200,96,6),c,6) for x,y,c in((120,256,"#edc98a"),(120,370,"#edc98a"),(120,484,"#edc98a"),(400,256,MGT),(400,370,MGT),(680,256,"#a9b89a"),(680,370,"#a9b89a")))+line(rr(400,484,200,96,6),6,INK,0.7,'stroke-dasharray="16 12"')+line("M260 710L200 940M740 710L800 940",18)+line("M260 710L200 940M740 710L800 940",9,WOOD_L)
def bankfront(): return shp("M60 350L500 120L940 350Z","#c9c0a8",11)+shp(rr(60,350,880,56,4),"#d9d0b8",10)+rect(90,406,820,450,"#4a4d55")+"".join(column(x,410,860,92,"#d4cbb4") for x in(160,330,670,840))+shp(rr(430,540,140,320,4),"#2a211d",9)+seg(500,540,500,860,6,BRASS)+shp(rr(40,856,920,50,4),"#b9b09a",10)+text("BANK","fell",74,500,312,INK,0.06)
def couch(): c="M130 640C130 560 170 530 240 530H720C780 430 860 430 900 470C930 500 930 570 920 610V690H130Z"; return shp(c,"#7c2f45",12)+hat(c,20,15,4,INK,0.4)+shp(rr(150,690,40,80,5),WOOD_D,8)+shp(rr(850,690,40,80,5),WOOD_D,8)+shp("M700 500C740 440 820 420 860 450C830 500 780 530 710 536Z",CREAM,8)
def orgtree(): X={0:(500,150),1:(230,430),2:(500,430),3:(770,430)}; b="".join(line(f"M500 150V290H{X[i][0]}V430",12) for i in(1,2,3))+"".join(line(f"M{X[i][0]} 430V600H{X[i][0]+d_}V720",10) for i in(1,2,3) for d_ in(-70,70)); return b+shp(rr(380,80,240,140,14),MGT,10)+bust_(500,196,1.6,CREAM)+"".join(shp(rr(x-95,370,190,120,12),LINEN,9) for _,(x,y) in list(X.items())[1:])+"".join(shp(rr(X[i][0]+d_-54,720,108,100,10),"#cfd8dc",8) for i in(1,2,3) for d_ in(-70,70))
def pdsa(): return "".join(PA.arc_arrow(500,500,330,i*90+8,i*90+84,92,c,170) for i,c in enumerate((MGT,ECO,PSY,GREEN)))+"".join(text(t,"fell",70,*[p+q for p,q in zip(PA.pol(500,500,140,45+i*90),(0,22))],INK) for i,t in enumerate(("plan","do","study","act")))
def sprout(): return shp("M500 780C380 690 220 690 100 740V880H900V740C780 690 620 690 500 780Z",CREAM,12)+seg(500,780,500,880,9)+"".join(line(f"M{500-s_*330} 790C{500-s_*230} 770 {500-s_*130} 780 {500-s_*50} 830",6,INK,0.6) for s_ in(1,-1))+line("M500 770C490 620 510 480 500 300",24)+line("M500 770C490 620 510 480 500 300",12,MOSS)+"".join(shp(f"M500 {y}C{500+s_*60*k} {y-180*k} {500+s_*240*k} {y-200*k} {500+s_*300*k} {y-140*k}C{500+s_*260*k} {y-20*k} {500+s_*120*k} {y+20*k} 500 {y}Z",MOSS,10)+line(f"M500 {y}C{500+s_*100*k} {y-92*k} {500+s_*180*k} {y-124*k} {500+s_*260*k} {y-132*k}",6) for s_,y,k in((1,520,1),(-1,600,1),(1,330,0.62),(-1,322,0.62)))
def scalesheart(): return balance(500,520,1.12,0,coin(0,-62,60,BRASS_L),shp(HEART,MGT,8))
def bubbles(): return bubble(370,250,600,220,"What did we miss?",CREAM,"felli",72,-1)+bubble(640,620,560,220,"Say more.","#f0d694","felli",72,1)
def lineboard(): return shp(rr(60,200,880,600,14),CREAM,14,WOOD)+line("M230 380H770M320 310L230 380L320 450M680 310L770 380L680 450",16)+line("M230 620H770M140 550L230 620L140 690M860 550L770 620L860 690",16)
def rowglasses(): return "".join(glassw(x,760,k) for x,k in((150,2.5),(395,2.05),(595,1.6),(752,1.2),(866,0.86)))+seg(40,760,960,760,14)
THINGS=[("work","amphora","Two-handled storage jar",C5(lambda: amphora(0,0,1),3.9)),("work","loom","Upright loom with clay weights",lambda: aloom(500,920,3.2)),("work","spinning-frame","Spinning frame with bobbins",lambda: frame_(500,820,2.05)),("work","silent-monitor","The silent monitor: a four-sided block in four colours",lambda: monitor(500,540,5.2,1)),
("work","gears","Two meshing gears",lambda: gear(370,560,280,18,STEEL,0.16,0.3,11,5)+gear(745,280,170,11,BRASS,0.2,0.3,10,5,8)),("work","stopwatch","Stopwatch with a decimal dial",lambda: shp(rr(460,70,80,110,10),BRASS,10)+shp("M700 190l60 -50l40 46l-58 52z",BRASS,8)+PA.dial(500,560,370,132,132,14)),("work","brick-wall","Unfinished brick wall",lambda: brickwall(70,850,6,8,140,80,3,5)),("work","car-chassis","Half-built motor car on wheels",lambda: chassis(490,700,2.7,3)),
("work","time-clock","Time clock with a card",timeclock),("work","punch-card","Punched card",punchcard),("work","andon-board","Signal board: station four needs help",lambda: g(andon(0,0,3),"translate(35 360) scale(3.1)")),("work","team-board","Work board with a free place",whiteboard),
("mind","pendulum","Pendulum on a stand",lambda: g(shp(rr(-90,-20,180,20,4),WOOD_D,5)+shp("M-8 -20V-330H8V-20Z",BRASS,5)+shp(rr(-60,-344,130,16,4),BRASS,5)+line("M56 -336L104 -120",5)+dot(106,-106,26,BRASS_L,6),"translate(470 930) scale(2.5)")),("mind","tuning-fork","Tuning fork, ringing",lambda: g("".join(line(f"M0 -120m{-r_} 0a{r_} {r_} 0 0 1 {2*r_} 0",5,PSY,round(0.95-r_/190,2)) for r_ in range(40,150,26))+shp(rr(-50,-24,100,24,4),"#c9a46a",5)+line("M0 -24V-60M-26 -190V-86C-26 -54 26 -54 26 -86V-190",14,INK)+line("M0 -24V-60M-26 -190V-86C-26 -54 26 -54 26 -86V-190",8,STEEL_L),"translate(500 900) scale(3)")),("mind","metronome","Metronome",metronome),("mind","row-of-glasses","Five glasses, each worth less than the last",rowglasses),
("mind","maze","Maze with one way through",lambda: PA.maze_lines(12,9,80,80,70,12)),("mind","inkblot","Inkblot of our own, not from any test",inkblot),("mind","two-lines","Two lines of equal length that do not look it",lineboard),("mind","couch","Couch with a pillow",couch),("mind","lantern","Lantern, lit",C5(LANTERN,6,500,520)),("mind","wheel-of-fortune","Wheel of fortune",lambda: line("M340 940L500 480L660 940",34)+line("M340 940L500 480L660 940",20,WOOD)+wheel(500,430,340,a0=202.5)+shp("M460 40H540L500 140Z",BRASS_L,9)),("mind","dream-cloud","Thought cloud",C5(lambda: shp(CLOUD,CREAM,5),2.5,500,560)),("mind","open-book-sprout","A seedling growing out of an open book",sprout),
("market","balance","Balance with a coin and a heart",scalesheart),("market","tilted-balance","Balance where a loss outweighs a gain",lambda: balance(500,520,1.12,13,coin(0,-62,60,BRASS_L),coin(0,-62,60,"#22252c"))),("market","coin-stacks","Three growing stacks of coins",coinstack),("market","loaf","Loaf of bread",C5(lambda: loaf(0,30,1),9,500,560)),("market","barrel","Barrel",C5(lambda: barrel(0,52,1),7.6,500,500)),("market","lemon","Lemon",lemon),("market","beehive","Beehive with four bees",beehive),("market","ledger","Account book, in and out",ledger),("market","abacus","Abacus",abacus),("market","bank-front","Bank with four columns",bankfront),("market","umbrella","Open umbrella",C5(lambda: umbrella(0,0,1,"#7c2f45"),5.2,500,480)),("market","crane","Building crane",lambda: crane(330,940,1.76,MGT)),
("ideas","thread-management","Reel of red thread: management",spool(MGT)),("ideas","thread-economics","Reel of gold thread: economics",spool(ECO)),("ideas","thread-psychology","Reel of blue thread: psychology",spool(PSY)),("ideas","three-threads","The three threads, braided",knot),("ideas","tree-with-three-roots","A tree with a red, a gold and a blue root",threadtree),("ideas","organisation-chart","Organisation chart",orgtree),("ideas","plan-do-study-act","Plan, do, study, act wheel",pdsa),("ideas","five-functions","Fayol's five functions, blank centre",lambda: g(k_fayol5(),"translate(-216 -48) scale(1.665)")),("ideas","needs-ladder","Ladder with five rungs",lambda: "".join(line(f"M{x} 940L{x2} 60",40,INK)+line(f"M{x} 940L{x2} 60",24,WOOD_L) for x,x2 in((290,350),(710,650)))+"".join(line(f"M{f(290+60*(940-y)/880)} {y}H{f(710-60*(940-y)/880)}",38,INK)+line(f"M{f(290+60*(940-y)/880)} {y}H{f(710-60*(940-y)/880)}",22,WOOD_L) for y in range(860,100,-180))),("ideas","speech-bubbles","Two speech bubbles: what did we miss, say more",bubbles),("ideas","round-table","Round table",lambda: rtable(500,470,860)),("ideas","good-enough-door","Green door marked good enough",lambda: shp("M260 800V360C260 90 740 90 740 360V800Z",GREEN,16)+dot(660,520,24,BRASS_L,8)+shp(rr(110,820,780,130,12),CREAM,12)+text("good enough","fell",92,500,914,INK))]
# =============== BACKGROUNDS: 1920 x 1080 (art right) and 1080 x 1920 (art top) ===============
def ropes(P,lw):
    """Three thick threads through given height lists; P = {strand: [(x, y), ...]}."""
    o=""
    for k in("management","economics","psychology"):
        d=smooth(P[k],False,1.0); o+=path(d,"none",INK,lw+9)+path(d,"none",STRAND[k],lw)+g(path(d,"none","#ffffff",lw*0.14,0.32),f"translate(0 {f(-lw*0.24)})")
    return o
def s_threads(w,h,d):
    b=rect(0,0,w,h,PAPER)+speckle(w,h,5,420,["#8a6b3c","#5d4527"],(0.8,3),(0.05,0.2)); n=60; amp=h*(0.20 if d else 0.10); cy=h*(0.5 if d else 0.30)
    P={k:[(-80+(w+160)*i/n,cy+amp*math.sin(i*0.2025+j*TAU/3)*(0.25+0.9*i/n if d else 0.8)+(j-1)*h*0.02) for i in range(n+1)] for j,k in enumerate(STRAND)}
    return b+ropes(P,30 if d else 26)
def s_mill(w,h,d):
    b=sky(w,h,[(0,"#10203a",1),(0.55,"#2f4d68",1),(1,"#c98a5a",1)])+stars(w,h*0.4,110,9)+moon(w*(0.80 if d else 0.66),h*(0.13 if d else 0.10),46); y=h*(0.74 if d else 0.60); x0=w*(0.42 if d else 0.06); W=w*(0.52 if d else 0.88); H=h*(0.44 if d else 0.32)
    b+=path(hills(w,y-h*0.13,h*0.03,4,h=h),"#1c3348")+path(hills(w,y-h*0.05,h*0.02,8,h=h),"#17283a")+shp(f"M{f(x0+W*0.86)} {f(y)}L{f(x0+W*0.88)} {f(y-H*1.5)}H{f(x0+W*0.94)}L{f(x0+W*0.96)} {f(y)}Z","#6b3b2c",6)+fogbank(W*0.5,y-H*1.62,H*0.4,"#c9b7a8",0.30,3,8,w*(0.4 if d else 0.2))
    b+=shp(rr(x0,y-H,W*0.84,H,0),"#7a4636",8)+shp(f"M{f(x0-14)} {f(y-H)}L{f(x0+36)} {f(y-H*1.16)}H{f(x0+W*0.84-36)}L{f(x0+W*0.84+14)} {f(y-H)}Z","#2a3444",7)+hat(f"M{f(x0)} {f(y-H)}h{f(W*0.84)}v{f(H)}h{f(-W*0.84)}Z",0,18,2.6,INK,0.3); nx,ny=(11,5) if d else (8,5); r=random.Random(6)
    for j in range(ny):
        for i in range(nx): cx,cy,ww,hh=x0+W*0.84*(i+0.24)/nx,y-H+H*(j+0.2)/ny,W*0.84/nx*0.52,H/ny*0.62; lit=r.random()<0.78; b+=shp(rr(cx,cy,ww,hh,2),GAS if lit else "#2a3444",4)+line(f"M{f(cx+ww/2)} {f(cy)}v{f(hh)}M{f(cx)} {f(cy+hh/2)}h{f(ww)}",2.6)
    b+=rect(0,y,w,h-y,"#1b3247")+seg(0,y,w,y,6)
    u,df=lin([(0,GAS,0.42),(1,GAS,0)]); b+=df+"".join(rect(x0+W*0.84*(i+0.24)/nx,y+10,W*0.84/nx*0.52,(h-y)*0.7,u) for i in range(nx) if i%4!=2)
    return b+"".join(f'<line x1="{f(x)}" y1="{f(yy)}" x2="{f(x+l)}" y2="{f(yy)}" stroke="#9fc0cf" stroke-width="3" stroke-opacity="{q}" stroke-linecap="round"/>' for x,yy,l,q in((r.uniform(0,w),r.uniform(y+14,h),r.uniform(30,150),round(r.uniform(0.12,0.4),2)) for _ in range(70)))
def s_lab(w,h,d):
    y=h*(0.72 if d else 0.52); b=rect(0,0,w,h,"#2f5148")+hat(f"M0 0H{w}V{f(y)}H0Z",45,26,2.6,"#1c3630",0.7)+rect(0,y,w,h-y,"#26403a"); X=w*(0.72 if d else 0.5); k=1.25 if d else 1.15
    b+=glow(X,h*0.2,w*0.5,"#ffe9a8",0.22)+g(shp(rr(0,0,560,320,4),"#26302d",14,WOOD)+line("M50 270H510M50 270V44",5,"#e9e4d2")+path("M50 76C110 170 240 240 500 256",stroke="#e9e4d2",w=6)+"".join(rect(70+i*70,270-q,40,q,"#e9e4d2",2,0.38) for i,q in enumerate((170,112,74,48,30,20))),f"translate({f(X-280*k)} {f(y-540*k)}) scale({k})")
    b+=table(X-470*k,y,940*k,h*0.6,WOOD,30,2)+g("".join(glassw(x,0,q,0.9) for x,q in((-10,1.3),(110,1.06),(208,0.84),(288,0.64),(350,0.46))),f"translate({f(X)} {f(y)}) scale({k})")
    return b+g(shp(rr(-90,-20,180,20,4),WOOD_D,5)+shp("M-8 -20V-330H8V-20Z",BRASS,5)+shp(rr(-60,-344,130,16,4),BRASS,5)+line("M56 -336L104 -120",5)+line("M56 -336L20 -118",3.5,INK,0.35)+dot(106,-106,26,BRASS_L,6)+circle(20,-106,24,BRASS,0.3),f"translate({f(X-320*k)} {f(y)}) scale({f2(k*0.66)})")+PA.dial(X-140*k,y-62*k,60*k,70,70,6,False)
def s_tower(w,h,d):
    b=sky(w,h,[(0,"#16213a",1),(0.7,"#4a6078",1),(1,"#c9a67a",1)])+stars(w,h*0.5,90,3); y=h*(0.93 if d else 0.62); X=w*(0.70 if d else 0.5); k=h*0.20 if d else w*0.92/4.28; b+=skyline(w,y,31,"#22304a",1.6)
    for j,n in enumerate((1,2,3,4)):
        ww=k*1.02*n+k*0.2; yy=y-(3-j)*k; b+=glow(X,yy-k/2,ww*0.8,"#ffd978",0.13)+shp(rr(X-ww/2,yy-k,ww,k,0),["#e9d6aa","#dfcaa0","#d3bd94","#c8b189"][j],7)
        for i in range(n): q=k/150; x=X-14*q+(i-(n-1)/2)*(ww-k*0.1)/n; b+=g(PA.inked(PA.person(seat=True,top=[MGT,GREEN,"#6b5a4a","#56636f"][j],bottom=INK,style=("short","bob","bun","bald")[(i+j)%4],hair_=("#2a211d","#6b4226","#8c8274")[i%3],skin=(SKIN,"#8a5a3c","#d9b48c")[(i+j)%3],collar=CREAM,arms=(((8,-62),(20,-60)),((12,-60),(24,-56)))),0.9),f"translate({f(x-28*q)} {f(yy-4)}) scale({f2(1.18*q)})")+desk(x+20*q,yy-4,0.78*q)
    return b+rect(0,y,w,h-y,"#1a2233")+seg(0,y,w,y,7)
def s_maze(w,h,d):
    n=22 if d else 26; c=(w/19 if d else h/24); W,_=PA.maze(n,31); dd="".join(f"M{f(-c*0.4+a*c)} {f(-c*0.7+b_*c)}L{f(-c*0.4+u_*c)} {f(-c*0.7+v*c)}" for a,b_,u_,v in W if b_*c<h+c and a*c<w+c); cx,cy=(w*0.70,h*0.50) if d else (w*0.5,h*0.34); R=h*0.36 if d else w*0.42
    b=rect(0,0,w,h,"#10182a")+line(dd,14,"#0a0f1c")+line(dd,7,"#2c3a58"); u,df=rad([(0,"#ffe9a8",1),(0.42,"#f7cf72",0.92),(0.8,"#c98a2e",0.5),(1,"#c98a2e",0)]); b+=df+circle(cx,cy,R*1.24,u)+clip(ell(cx,cy,R,R),line(dd,18,INK)+line(dd,9,"#8a4a34"))
    k=R/290; b+=g(g(glow(0,-60,130,"#ffe9a8",0.55)+shp("M-44 0V-90C-44 -140 44 -140 44 -90V0Z",GREEN,7)+dot(26,-52,6,BRASS_L,3),"translate(236 6) scale(1.1)")+pers(0,156,330,top=PSY,bottom="#20262f",collar=CREAM,hair_="#4a2f1e",arms=(((-12,-60),(-9,-46)),((13,-70),(24,-76))),ink=1.2)+g(LANTERN(),"translate(80 -28) scale(1.05)"),f"translate({f(cx-40*k)} {f(cy)}) scale({f2(k)})")
    return b
def s_fields(w,h,d):
    y0=h*(0.46 if d else 0.32); X=w*(0.66 if d else 0.5); b=sky(w,y0+40,[(0,"#8fc0cc",1),(0.6,"#f6e3ae",1),(1,"#f7c873",1)])+glow(X,y0-40,w*0.42,"#fff6d8",0.95)+circle(X,y0-56,78,"#fff3c4",1,f'stroke="{INK}" stroke-width="5"')+"".join(seg(*PA.pol(X,y0-56,102,a),*PA.pol(X,y0-56,146 if a%30 else 182,a),6,ECO) for a in range(-90,91,15))
    b+=path(hills(w,y0-h*0.05,h*0.022,14),"#8fa06a",INK,5)+path(hills(w,y0,h*0.012,3),"#7f9459",INK,5); F=["#a9b36a","#d9b95a","#8fa06a","#c2b45e","#93a86a","#cdaa50"]; n=8; A=lambda i,t: (X+(i-n/2)*w*lerp(0.095,0.34,t),lerp(y0+14,h+10,t))
    b+="".join(shp("M"+"L".join(f"{f(x)} {f(y)}" for x,y in(A(i,0),A(i+0.93,0),A(i+0.93,1),A(i,1)))+"Z",F[i%6],5)+"".join(line(f"M{f(A(i+q/6,0)[0])} {f(A(i,0)[1])}L{f(A(i+q/6,1)[0])} {f(A(i,1)[1])}",2.4,INK,0.2) for q in range(1,6)) for i in range(n))
    b+=shp(f"M{f(X-14)} {f(y0+10)}C{f(X-90)} {f(y0+h*0.10)} {f(X+110)} {f(y0+h*0.18)} {f(X-40)} {f(y0+h*0.30)}C{f(X-190)} {f(y0+h*0.42)} {f(X-20)} {f(y0+h*0.5)} {f(X-150)} {f(h+20)}H{f(X+190)}C{f(X+250)} {f(y0+h*0.5)} {f(X+110)} {f(y0+h*0.42)} {f(X+190)} {f(y0+h*0.28)}C{f(X+240)} {f(y0+h*0.16)} {f(X+40)} {f(y0+h*0.1)} {f(X+24)} {f(y0+10)}Z","#6fb0c4",6)
    k=1.5 if d else 1.35; tx=w*(0.92 if d else 0.86); ty=y0+h*0.12; b+=olive(tx,ty,k,6)+"".join(line(f"M{f(tx)} {f(ty-6)}C{f(tx+a*0.6)} {f(ty+50)} {f(tx+b_*0.6)} {f(ty+90)} {f(tx+c*0.6)} {f(ty+130)}",13+j,INK if j else c_) for a,b_,c,c_ in((-40,-90,-190,MGT),(-4,-16,-40,ECO),(40,70,120,PSY)) for j in(6,0))
    q=1.0 if d else 0.95; Y=y0+h*(0.27 if d else 0.22); return b+pers(X-330*q,Y+40,250*q,top=GREEN,bottom="#5a4634",body="skirt",hat_="scarf",hatc=ECO,skin="#6b4226",hair_="#17110f",arms=(((8,-62),(20,-56)),((12,-64),(24,-72))))+pers(X+(300 if d else 205)*q,Y+44,250*q,flip=True,top=MGT,bottom="#3f4a55",hat_="hard",hatc=ECO,arms=(((8,-62),(18,-54)),((12,-62),(22,-58))))
SCENES=[("three-threads","The three threads weave across plain paper",s_threads),("mill-at-night","A spinning mill at night, windows lit, over a river",s_mill),("measuring-table","A laboratory table with pendulum, clock and five glasses",s_lab),("lit-offices","An office tower at dusk, one more desk on every floor",s_tower),("lantern-in-the-maze","Someone with a lantern finds a good-enough door",s_maze),("shared-fields","Sunrise over shared fields and one river",s_fields)]
# =============== POSTERS ===============
def frame2(w,h,fg=INK): return line(f"M26 26H{w-26}V{h-26}H26Z",6,fg)+line(f"M42 42H{w-42}V{h-42}H42Z",2.5,fg)
def ptitle(t,sub,w,y,s=104,fg=INK): return text(t,"fell",s,w/2,y,fg,maxw=w-180)+text(sub,"felli",s*0.42,w/2,y+s*0.72,fg,0.01,maxw=w-200)
def paperbg(w,h,seed): return rect(0,0,w,h,PAPER)+speckle(w,h,seed,int(w*h/9000),["#8a6b3c","#5d4527"],(0.8,2.8),(0.05,0.2))
TIME=[("4th c. BCE","Xenophon writes a book on running a household","me"),("4th c. BCE","Plato pictures the mind as a driver with two horses","p"),("1377","Ibn Khaldun describes how shared work makes plenty","e"),("1759","Adam Smith starts from sympathy","ep"),("1776","Smith's pin factory and the invisible hand","e"),("1832","Babbage pays for exactly the skill each step needs","me"),("1855","The Erie Railroad draws its organisation","m"),("1860","Fechner measures sensation","p"),("1867","Marx asks who keeps the value of a working day","e"),("1871","Jevons and Menger: value lies in the next unit","e"),("1879","Wundt's laboratory opens in Leipzig","p"),("1885","Ebbinghaus tests his own memory","p"),("1911","Taylor: the system must be first","m"),("1913","Ford's moving line; Münsterberg tests workers","mp"),("1914","Lillian Gilbreth, The Psychology of Management","mp"),("1916","Fayol names five tasks of a manager","m"),("1924","Follett: power with, not power over","mp"),("1924","Hawthorne's lamps are switched on","mp"),("1936","Keynes: moods move markets","ep"),("1943","Maslow lists human needs","p"),("1947","Simon: choosing with limits","mep"),("1950","Deming lectures in Japan","m"),("1951","Trist and Bamforth go down a coal mine","mp"),("1956","Miller counts what the mind can hold","p"),("1960","McGregor: Theory X and Theory Y","mp"),("1970","Akerlof's market for lemons","e"),("1979","Kahneman and Tversky: losses weigh more","ep"),("1990","Ostrom: how neighbours share","me"),("1999","Edmondson: safe to speak","mp"),("2015","100 psychology studies are run again","p"),("2022","The evidence for nudges is checked again","ep")]
def p_timeline():
    """The threads really cross here: the fields that share an event run side by side at its bead, any other field steps aside."""
    w=1600; top=360; dy=88; h=top+dy*len(TIME)+190; b=paperbg(w,h,4)+frame2(w,h)+ptitle("Three threads","how management, economics and psychology looked at people at work",w,160,116)
    X=dict(m=740,e=800,p=860); K=dict(m=MGT,e=ECO,p=PSY); Y=[top+dy*(i+0.5) for i in range(len(TIME))]; pos=[]
    for _,_,ks in TIME: pos.append(dict(m=776,e=800,p=824) if len(ks)==3 else dict(m=759,e=783,p=860) if ks=="me" else dict(m=740,e=817,p=841) if ks=="ep" else dict(m=759,p=783,e=860) if ks=="mp" else dict(X))
    for k in "epm":
        P=[(X[k],top-60)]+[(q[k],y) for q,y in zip(pos,Y)]+[(X[k],h-120)]; d_="M%s %s"%(f(P[0][0]),f(P[0][1]))+"".join(f"C{f(a[0])} {f((a[1]+q[1])/2)} {f(q[0])} {f((a[1]+q[1])/2)} {f(q[0])} {f(q[1])}" for a,q in zip(P,P[1:])); b+=path(d_,"none",INK,20)+path(d_,"none",K[k],13)
    b+="".join(circle(X[k],top-66,25,INK)+circle(X[k],top-66,21,K[k])+text(k.upper(),"fell",32,X[k],top-55,CREAM) for k in "mep")
    for i,(y,(yr,t,ks)) in enumerate(zip(Y,TIME)):
        L=i%2==0; xs=[pos[i][q] for q in ks]; a,c=min(xs)-16,max(xs)+16; x0,x1=(a-6,690) if L else (c+6,910); b+=seg(x0,y,x1,y,4,INK)+shp(rr(a,y-15,c-a,30,15),CREAM,6)+text(yr,"fell",44,x1+(-14 if L else 14),y+15,INK,0.02,"end" if L else "start")
        tw=twidth(yr,"fell",44,0.02); xx=x1+(-30-tw if L else 30+tw); room=xx-80 if L else w-80-xx; t_,n=wraptext(t,"fellr",32,xx,y+(10 if twidth(t,"fellr",32)<=room else -8),INK,room,1.08,"end" if L else "start"); b+=t_
    return b+"".join(circle(x,h-88,17,INK)+circle(x,h-88,14,STRAND[k])+text(k[0].upper(),"fell",22,x,h-80,CREAM)+text(k,"fellr",34,x+30,h-77,INK,0.01,"start") for x,k in((430,"management"),(730,"economics"),(1010,"psychology")))
TIME_H=360+88*len(TIME)+190
def p_heads():
    w,h=1600,2000; b=paperbg(w,h,6)+frame2(w,h)+ptitle("What is a person at work?","twelve answers, each useful for a while",w,176,112); 
    for i,(n,t,fn) in enumerate(HEADS): x,y=70+(i%4)*365,330+(i//4)*530; b+=g(fn(),f"translate({x} {y}) scale(0.365)")+text(t,"fell",32,x+182,y+412,INK,maxw=345)+text(CHAPTERS[i][1],"fellr",25,x+182,y+446,MU,maxw=340)
    return b+text("None of them is the whole person.","felli",48,w/2,h-88,INK)
MYTHS=[("Maslow drew a pyramid of needs","He never did. Others drew it, years later.",PSY),("At Hawthorne, any change of light raised output","The famous pattern is not in the original numbers.",MGT),("Smith preached selfishness","His first book opens with sympathy.",ECO),("Drucker said: what gets measured gets managed","His own institute says he did not.",MGT),("Freud compared the mind to an iceberg","Not in anything he published.",PSY),("Weber wrote of an iron cage","His translator did. Weber wrote of a shell hard as steel.",MGT),("Economics is the dismal science because of Malthus","Carlyle coined the insult in a tract defending slavery.",ECO),("A 1908 law proves that some stress helps work","That study gave mice shocks and timed their learning.",PSY)]
def p_myths():
    w,h=1600,2100; b=paperbg(w,h,8)+frame2(w,h)+ptitle("Taught wrong","eight stories the record does not support",w,180,130)
    for i,(m,t,c_) in enumerate(MYTHS):
        y=360+i*204; b+=(shp(rr(80,y,1440,184,10),"#e8dbbb",5)+dot(168,y+92,50,c_,6)+text(str(i+1),"fell",58,168,y+112,CREAM)); tw=min(twidth(m,"fellr",44),1240); b+=text(m,"fellr",44,250,y+76,MU,0,"start",1240)+seg(244,y+64,256+tw,y+58,5,BLOOD)+text(t,"fell",46,250,y+146,INK,0,"start",1240)
    return b+text("Sources for each: PERSPECTIVES_KIT.md","fellr",32,w/2,h-68,MU)
def quote(s,x,y,size,maxw,col=INK,lead=1.2): t,n=wraptext(s,"felli",size,x,y,col,maxw,lead,"mid"); return t,y+(n-1)*size*lead
def p_smith():
    w,h=1600,2000; b=paperbg(w,h,10)+frame2(w,h)+ptitle("One Smith, two books","read them together",w,176,120)+g(scalesheart(),"translate(400 300) scale(0.8)")
    t,y=quote("It is not from the benevolence of the butcher, the brewer, or the baker that we expect our dinner, but from their regard to their own interest.",430,1270,56,620); b+=t+text("The Wealth of Nations, 1776","fellr",34,430,y+72,MU)
    t,y=quote("How selfish soever man may be supposed, there are evidently some principles in his nature, which interest him in the fortune of others.",1170,1270,56,620); b+=t+text("The Theory of Moral Sentiments, 1759","fellr",34,1170,y+72,MU)
    return b+seg(800,1220,800,1790,3,INK,0.6)+text("Adam Smith","fell",60,800,h-90,INK)
def p_system():
    w,h=1600,2000; b=rect(0,0,w,h,"#8c2a20")+hat(f"M0 0H{w}V{h}H0Z",45,26,3,"#6a1c15",0.6)+gear(800,760,560,26,"#8d98a0",0.12,0,14,0)+circle(800,760,400,CREAM,1,f'stroke="{INK}" stroke-width="12"')+g(PA.inked(PA.person(top=ECO,bottom="#2a2f3b",hat_="cap",hatc="#5a4634",arms=(((-10,-66),(-24,-74)),((13,-66),(24,-74)))),1),"translate(790 1070) scale(6.2)")
    t,y=quote("In the past the man has been first; in the future the system must be first.",800,1520,74,1300,CREAM); b+=t+text("F. W. Taylor, The Principles of Scientific Management, 1911","fellr",36,800,y+90,"#f0d694",0.02)
    return b+text("And who decides what the system is for?","fell",52,800,h-86,CREAM,maxw=1400)+frame2(w,h,"#f0d694")
def p_habit():
    w,h=1600,2000; b=rect(0,0,w,h,"#1f3a5c")+hat(f"M0 0H{w}V{h}H0Z",-45,26,3,"#16294a",0.6); cx,cy=800,850; R=440
    b+=circle(cx,cy,R,"none",1,f'stroke="{INK}" stroke-width="120"')+circle(cx,cy,R,"none",1,f'stroke="{BRASS}" stroke-width="98"')+circle(cx,cy,R+34,"none",0.8,f'stroke="{BRASS_L}" stroke-width="8"')+"".join(line(f"M{f(PA.pol(cx,cy,90,a)[0])} {f(PA.pol(cx,cy,90,a)[1])}Q{f(PA.pol(cx,cy,250,a+16)[0])} {f(PA.pol(cx,cy,250,a+16)[1])} {f(PA.pol(cx,cy,R-46,a)[0])} {f(PA.pol(cx,cy,R-46,a)[1])}",q,c) for a in range(0,360,60) for q,c in((56,INK),(38,BRASS)))+dot(cx,cy,104,BRASS,12)+dot(cx,cy,40,CREAM,10)
    F=[dict(),dict(style="bun",body="skirt",top=MGT),dict(hat_="cap",top=ECO),dict(style="bob",body="skirt",top=GREEN,skin="#8a5a3c"),dict(top="#7a5a86"),dict(hat_="fedora",top="#5d7f86")]
    b+="".join(g(PA.inked(PA.person(**{**dict(bottom="#20262f",arms=(((9,-63),(-12,-56)),((13,-62),(15,-52)))),**k}),1.2),f"translate({f(PA.pol(cx,cy,R+60,-50+i*20)[0])} {f(PA.pol(cx,cy,R+60,-50+i*20)[1])}) rotate({-50+i*20}) scale(1.7)") for i,k in enumerate(F))
    t,y=quote("Habit is thus the enormous fly-wheel of society, its most precious conservative agent.",800,1540,72,1300,CREAM); return b+t+text("William James, The Principles of Psychology, 1890","fellr",38,800,y+96,"#f0d694",0.02)+frame2(w,h,"#f0d694")
def p_ask():
    w,h=1600,2000; b=paperbg(w,h,12)+frame2(w,h)+ptitle("Four questions for any idea","about people at work",w,180,108); Q=[("Who was looking, and at whom?","Ebbinghaus studied one person: himself.",PSY,lambda: PA.h_senses()),("What did they count?","A stopwatch counts seconds. It does not count tiredness.",MGT,lambda: PA.h_motion()),("What did they leave out?","The pin factory made more pins, and duller days.",ECO,lambda: PA.h_hands()),("Has anyone tried it again?","When 100 psychology studies were repeated, 36% gave a clear result again.",PSY,lambda: PA.h_learner())]
    for i,(q,a,c,fn) in enumerate(Q): y=350+i*380; b+=shp(rr(80,y,1440,350,12),"#e8dbbb",5)+rect(83,y+3,22,344,c)+g(fn(),f"translate(110 {y+14}) scale(0.32)"); t,n=wraptext(q,"fell",66,480,y+130,INK,980,1.1,"start"); b+=t; t,_=wraptext(a,"fellr",44,480,y+130+(n-1)*72+86,MU,980,1.16,"start"); b+=t
    return b
POSTERS=[("three-threads-timeline","Timeline poster: 31 moments from Xenophon to the 2022 nudge check",p_timeline,(1600,TIME_H)),("twelve-answers","What is a person at work? Twelve heads, twelve answers",p_heads,(1600,2000)),("taught-wrong","Eight popular stories the record does not support",p_myths,(1600,2100)),("one-smith-two-books","Adam Smith on interest and on sympathy, side by side",p_smith,(1600,2000)),("the-system-must-be-first","Taylor's sentence of 1911, and a question back",p_system,(1600,2000)),("the-fly-wheel-of-habit","William James on habit, 1890",p_habit,(1600,2000)),("four-questions","Four questions to ask about any idea",p_ask,(1600,2000))]
# =============== PATTERNS, seamless 800 x 800 ===============
from detective_kit import toss, anim
def t_heads(): return rect(0,0,800,800,"#e3d3ac")+toss([(133+(i%3)*267-(133 if (i//3)%2 else 0),133+(i//3)*267,140,g(HEADS[i][2](),"scale(0.2) translate(-500 -560)")) for i in range(9)])
def t_pins():
    pin=lambda a: g(seg(0,-34,0,40,6,"#f0e6cf")+circle(0,-40,10,BRASS_L),f"rotate({a})"); return rect(0,0,800,800,"#7a231b")+toss([(50+i*100+(50 if j%2 else 0),50+j*100,60,pin((i*37+j*61)%180-90)) for j in range(8) for i in range(8)])
def t_weave():
    b=rect(0,0,800,800,"#efe3c6"); n=42
    for j in range(4):
        for q,k in enumerate(STRAND): P=[(-20+20*i,100+j*200+58*math.sin(TAU*(i*20-20)/400+q*TAU/3)) for i in range(n+1)]; d="M"+"L".join(f"{f(x)} {f(y)}" for x,y in P); b+=path(d,"none",INK,24)+path(d,"none",STRAND[k],16)
    return b
def t_tools(): E=lambda fn,x,y,s_,a: (x,y,520*s_,g(fn(),f"rotate({a}) scale({s_}) translate(-500 -500)")); D={n:fn for _,n,_,fn in THINGS}; return rect(0,0,800,800,"#23404a")+toss([E(D[n],x,y,s_,a) for n,x,y,s_,a in(("stopwatch",140,140,0.22,-10),("balance",420,130,0.23,0),("silent-monitor",660,170,0.24,8),("gears",250,400,0.22,0),("lemon",530,390,0.2,-14),("amphora",770,430,0.22,6),("metronome",110,650,0.22,-6),("tuning-fork",400,650,0.22,10),("coin-stacks",650,660,0.2,0))])
PATTERNS=[("twelve-heads","Nine of the heads on warm paper",t_heads),("pins","Tossed pins on deep red",t_pins),("three-thread-weave","The three threads, woven edge to edge",t_weave),("tools-of-three-trades","Stopwatch, balance, monitor, gears, lemon and more on dark teal",t_tools)]
# =============== LOOPS (SMIL, no script) ===============
def rotn(vals,T): return f'<animateTransform attributeName="transform" type="rotate" values="{";".join(vals)}" dur="{T}s" repeatCount="indefinite"/>'
def L_pendulum():
    n=48; a=[22*math.cos(TAU*i/n) for i in range(n+1)]; return shp(rr(200,700,400,34,8),WOOD_D,8)+shp("M388 700V120H412V700Z",BRASS,8)+shp(rr(300,96,200,30,8),BRASS,8)+line(f"M{f(PA.pol(400,120,480,204)[0])} {f(PA.pol(400,120,480,204)[1])}A480 480 0 0 0 {f(PA.pol(400,120,480,156)[0])} {f(PA.pol(400,120,480,156)[1])}",5,INK,0.6)+f'<g transform="translate(400 120)"><g>{rotn([f"{-v:.2f}" for v in a],3)}{line("M0 0V430",8)}{dot(0,440,46,PSY,10)}</g></g>'+dot(400,120,12,BRASS_L,6)
def L_wheel(): return f'<g transform="translate(400 400)"><g>{rotn(["0","360"],8)}{"".join(PA.arc_arrow(0,0,270,i*90+8,i*90+84,74,c,138) for i,c in enumerate((MGT,ECO,PSY,GREEN)))}</g></g>'+"".join(f'<g opacity="0.35">{anim("opacity",[("1" if (j//6)%4==i else "0.35") for j in range(25)],8,'calcMode="discrete"')}{text(t,"fell",62,*[p+q for p,q in zip(PA.pol(400,400,112,45+i*90),(0,20))],INK)}</g>' for i,t in enumerate(("plan","do","study","act")))
def L_braid():
    w,h,T=1920,1080,12; b=paperbg(w,h,5); n=96; o=""
    for q,k in enumerate(STRAND): P=[(-1000+3840*i/n,540+170*math.sin(TAU*(-1000+3840*i/n)/960+q*TAU/3)) for i in range(n+1)]; d="M"+"L".join(f"{f(x)} {f(y)}" for x,y in P); o+=path(d,"none",INK,44)+path(d,"none",STRAND[k],32)
    return b+f'<g><animateTransform attributeName="transform" type="translate" values="0 0;960 0" dur="{T}s" repeatCount="indefinite"/>{o}</g>'
def L_lantern():
    w,h=1920,1080; fl=[0.0,0.10,0.03,0.12,0.02,0.08,0.0,0.14,0.04,0.09,0.0]; return s_maze(w,h,True)+f'<g opacity="0">{anim("opacity",[f"{v*3:.2f}" for v in fl],7)}{glow(w*0.72,h*0.46,h*0.42,"#fff3c4",0.9)}</g>'
LOOPS=[("measuring-pendulum","Loading animation: a pendulum swings (transparent)",L_pendulum,(800,800)),("improvement-wheel","Loading animation: plan, do, study, act turns (transparent)",L_wheel,(800,800)),("three-threads-moving","The three threads travel across the page",L_braid,(1920,1080)),("lantern-flicker","The lantern flickers in the maze",L_lantern,(1920,1080))]
# =============== output ===============
WI,HE,CU,TW,CO,IE,LE,GR,TR,TC,RA=("wisdom-and-learning","heritage-and-tradition","innovation-and-curiosity","teamwork-and-community","dialogue-and-collaboration","integrity-and-ethics","leadership-and-vision","growth-and-renewal","trust-and-stability","transformation-and-change","risk-awareness-and-resilience")
VAL=dict(management=[LE,TW],economics=[TR,RA],psychology=[CU,GR]); TYPES=["chapters","cards","elements","scenes","posters","patterns","loops"]
def share(s):
    """Letters are outlines. Store each repeated outline once and point to it."""
    pat=re.compile(r'<path transform="translate\((-?\d+) 0\)" d="([^"]+)"/>'); n=collections.Counter(d for _,d in pat.findall(s)); ids={d:f"c{i}" for i,(d,c) in enumerate((d,c) for d,c in n.items() if c>1 and len(d)>60)}
    s=pat.sub(lambda m: f'<use href="#{ids[m[2]]}" x="{m[1]}"/>' if m[2] in ids else m[0],s); return s.replace(">",">"+"<defs>"+"".join(f'<path id="{i}" d="{d}"/>' for d,i in ids.items())+"</defs>",1) if ids else s
def build(only=()):
    index=json.load(open(OUT+"/kit.json")) if only and os.path.exists(OUT+"/kit.json") else []; index=[r for r in index if r["type"] not in only]
    for t_ in(only or TYPES): shutil.rmtree(f"{OUT}/{t_}",ignore_errors=True)
    def write(sub_,name,w,h,fn,desc,use,values,form="",**kw):
        if only and sub_ not in only: return
        os.makedirs(f"{OUT}/{sub_}",exist_ok=True); reset(); fname=f"{name}{'--'+form if form else ''}.svg"; open(f"{OUT}/{sub_}/{fname}","w",encoding="utf-8").write(share(svg(w,h,fn())))
        index.append(dict(file=f"{sub_}/{fname}",name=name,type=sub_,form=form or sub_,width=w,height=h,description=desc,culture_values=values,suggested_use=use,origin="original artwork generated by tools/perspectives_kit.py",**kw))
    for i,(n,y,q,k) in enumerate(CHAPTERS): write("chapters",f"{i+1:02d}-{n}",1200,1200,chap(i),HEADS[i][1],"chapter opener, story card, course module cover",[WI,TC],years=y,question=q,threads={"all":["management","economics","psychology"],"ep":["economics","psychology"],"me":["management","economics"],"mp":["management","psychology"],"apart":[]}[k])
    for n,st,t,who,fn,note in CARDS: write("cards",n,1000,1200,(lambda st=st,t=t,who=who,fn=fn,note=note: card(st,t,who,fn(),note)),t,"teaching card, slide, handout",[WI]+VAL[st[0]],strands=list(st),credit_line=who,text=note)
    for n,t,fn in HEADS: write("elements",f"head-{n}",1000,1000,fn,f"Head in profile: {t[0].lower()+t[1:]}","transparent icon for a chapter, a role or a point of view",[WI,CU],group="heads")
    for n,d,fn in PEOPLE: write("elements",n,1000,1000,fn,d,"transparent figure for scenes and slides",[TW,HE],group="people")
    for gr,n,d,fn in THINGS: write("elements",n,1000,1000,fn,d,"transparent object for scenes, slides and stickers",[CU,WI],group=gr)
    for n,d,fn in SCENES: write("scenes",n,1920,1080,lambda: fn(1920,1080,True),d,"login or title background: art right, form left",[WI,CU],"desktop"); write("scenes",n,1080,1920,lambda: fn(1080,1920,False),d,"mobile splash: art top, form bottom",[WI,CU],"mobile")
    for n,d,fn,(w,h) in POSTERS: write("posters",n,w,h,fn,d,"poster, cover or slide",[WI,IE])
    for n,d,fn in PATTERNS: write("patterns",n,800,800,fn,d,"seamless tile for backgrounds and print",[HE,CU])
    for n,d,fn,(w,h) in LOOPS: write("loops",n,w,h,fn,d,"loading animation" if w==800 else "animated background",[CU])
    index.sort(key=lambda r: TYPES.index(r["type"])); json.dump(index,open(OUT+"/kit.json","w"),indent=1,ensure_ascii=False); print(len(index),dict(collections.Counter(r["type"] for r in index)))
if __name__=="__main__": build(tuple(sys.argv[2:]))
