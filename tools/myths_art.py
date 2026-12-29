"""Figures, props and places for the twelve Greek myths. Everything takes a Tech: the same drawing can be made in full colour
(NAT), black-figure (BF), red-figure (RF) or white-ground (WG). Figures are 100 units tall, feet on y=0, facing right. Deterministic."""
import math, random, re
from perspectives_art import *
import sisyphus_art as SA
from sisyphus_art import figure, robed, skeleton, head_paths, sm, wing, eagle, lyre, boat, hydria, chain, bolt, throne, staff, petasos, polos, rays, boulder, waves, meander, tongues, palmettes, rosette, inscribe, add, norm, sub, perp, rot, lerp, mix, f2, GLYPH, TAU
from sisyphus_kit import put
from detective_kit import sky, fogbank, hills, water, stars, fire, moon
GLYPH.update({"X":"M0.6 0L7.4 10M7.4 0L0.6 10","Ξ":"M1 0.6H7M2 5.2H6M1 10H7","Ψ":"M1 0C1 6 7 6 7 0M4 0V10"})
class Tech:
    def __init__(s,**k): s.__dict__.update(k)
    def st(s,**k): return {**dict(skin=s.skin,line=s.l,cloth=s.red,hair=s.hair,accent=s.acc,w=s.w),**k}
    def man(s,pose,cloth="loin",col=None,skin=None,hair=None,**k): return figure(pose,s.st(cloth=col or s.red,skin=skin or s.skin,hair=hair or s.hair),cloth=cloth,**k)
    def rob(s,pose,robe=None,over=None,female=False,skin=None,hair=None,**k): return robed(pose,s.st(),skin=skin or (s.fskin if female else s.skin),robe=robe or s.robe,over=over or s.over,female=female,hair=hair or (s.hair if female or s.name!="black" else None),**k)
GLOSS="#17110d"; CLAYC="#d9824a"
NAT=Tech(name="colour",bg=PAPER,d=WOOD,d2=WOOD_L,l=INK,red="#a5302a",white=CREAM,gold=BRASS,skin="#c98d62",fskin="#ecd0ae",hair="#2b1d17",robe="#e9dcbd",over="#a5302a",acc=BRASS,w=0.62,stone="#b9ab8e",water="#2f6f78",leaf="#5e7d4c")
BF=Tech(name="black",bg=CLAYC,d=GLOSS,d2="#3a2419",l=CLAYC,red="#7d1f17",white="#f1e4cb",gold="#d9a441",skin=GLOSS,fskin="#f1e4cb",hair=GLOSS,robe=GLOSS,over="#7d1f17",acc="#8c2a1d",w=0.55,stone=GLOSS,water=GLOSS,leaf=GLOSS)
RF=Tech(name="red",bg=GLOSS,d="#d0713a",d2="#b35c2c",l=GLOSS,red="#a13a22",white="#f1e4cb",gold="#e2b04a",skin="#d0713a",fskin="#dc8450",hair=GLOSS,robe="#d0713a",over="#b35c2c",acc="#8c2a1d",w=0.6,stone="#d0713a",water="#d0713a",leaf="#d0713a")
WG=Tech(name="white",bg="#f0e5cc",d="#8d6a45",d2="#c2a06a",l="#3c2318",red="#a8432c",white="#fbf5e4",gold="#cf9a38",skin="#f0e0c0",fskin="#fbf3df",hair="#3c2318",robe="#e6cf9a",over="#a8432c",acc="#a8432c",w=0.55,stone="#cdb58a",water="#6e8f92",leaf="#7d8a55")
def sil(c,line=None,w=0.5): return Tech(name="sil",bg=c,d=c,d2=c,l=line or c,red=c,white=c,gold=c,skin=c,fskin=c,hair=c,robe=c,over=c,acc=line or c,w=w,stone=c,water=c,leaf=c)
CALM=dict(foot1=(6,0),foot2=(-5,0)); STEP=dict(hip=(0,-51),lean=5,foot1=(15,0),foot2=(-15,0),fa2=22); SEAT=dict(hip=(0,-30),lean=2,foot1=(24,0),foot2=(17,0))
def flat(b,c): return re.sub(r'(fill|stroke|stop-color)="(#[0-9a-fA-F]{3,6})"',lambda m: f'{m[1]}="{c}"',b)
def rim(b,c,dx=-1.1,dy=-0.9): return g(flat(b,c),f"translate({dx} {dy})")+b                                       # a lit edge on one side
def ghost(b,op): return f'<g opacity="{op}">{b}</g>'
def oval(x,y,a,b,c,op=1,extra=""): return f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(a)}" ry="{f(b)}" fill="{c}" fill-opacity="{op}" {extra}/>'
def bust(p,T,female=False,beard=True,eye="open",hair=None,skin=None,fillet=True):
    """Neck and head only, for sirens, giants and masks. eye: open, closed or band."""
    S=skeleton(p); H=head_paths(S,female,beard); sk=skin or (T.fskin if female else T.skin); w=T.w; hc=hair or T.hair; o="".join(path(sm(q),"none",T.l,w*2.3) for q in(H["neckp"],H["face"]))+path(sm(H["face"]),sk)+path(sm(H["neckp"]),sk)+path(sm(H["hair"]),hc,T.l,w)
    if fillet: o+=path(sm(H["fillet"],False),stroke=T.acc,w=w*3)
    if "beard" in H: o+=path(sm(H["beard"]),T.acc if T.name=="black" and not hair else hc,T.l,w*0.9)
    else: o+=path(sm(H["mouth"],False),stroke=T.l,w=w*0.8)
    ec=T.l if sk!="#f1e4cb" else "#5a1a12"; o+=path(sm(H["brow"],False),stroke=ec,w=w*0.9)+(path(sm(H["eye"]),T.white if T.name=="colour" else "none",ec,w*0.9)+circle(H["pupil"][0],H["pupil"][1],0.75,ec) if eye=="open" else path(sm([H["eye"][0],add(H["eye"][3],(0,0.6)),H["eye"][2]],False),stroke=ec,w=w*1.2) if eye=="closed" else "")
    if eye=="band": o+=band(H,T)
    return o
def band(H,T):
    c,a,m=H["c"],H["a"],1 if H["eye"][2][0]>H["eye"][0][0] else -1; Q=lambda P:[add(c,rot((x*m,y),a)) for x,y in P]
    return path(sm(Q([(5.9,-2.6),(6.4,0.7),(1.5,1.2),(-6.3,1.4),(-6.6,-1.2),(0.5,-1.8)])),T.white,T.l,T.w)+path(sm(Q([(-6.2,0.4),(-10,3.2),(-9.4,8.4),(-7.6,8),(-7.4,3.6)])),T.white,T.l,T.w)
# ---------------- plants, water, rock, sky ----------------
def leaf(x,y,a,l,w,c,ln=None,lw=2): return g(path(f"M0 0Q{f(l*0.45)} {f(-w)} {f(l)} 0Q{f(l*0.45)} {f(w)} 0 0Z",c,ln or "none",lw)+(path(f"M2 0H{f(l*0.8)}",stroke=ln,w=lw*0.6,op=0.7) if ln else ""),f"translate({f(x)} {f(y)}) rotate({f(a)})")
def fruit(k,x,y,s,T):
    L=T.l; w=2.2/s if s else 2; C=dict(pom=("#a9302b","#d9604a"),pear=("#c8b04a","#ecd98a"),apple=("#b8442f","#e58a5a"),fig=("#5b3a5e","#8d6590"),olive=("#6f7a3a","#a5ae66")) if T.name=="colour" else {q:(T.red if q in("pom","fig") else T.d,T.white) for q in("pom","pear","apple","fig","olive")}; c,h=C[k]
    D=dict(pom="M0 0C16 0 22 14 18 26C16 36 8 42 5 43L8 52L2 48L0 53L-2 48L-8 52L-5 43C-8 42 -16 36 -18 26C-22 14 -16 0 0 0Z",pear="M0 0C7 2 7 12 10 20C18 28 18 46 0 47C-18 46 -18 28 -10 20C-7 12 -7 2 0 0Z",apple="M0 3C10 -4 22 4 20 20C18 34 8 38 0 35C-8 38 -18 34 -20 20C-22 4 -10 -4 0 3Z",fig="M0 0C5 6 16 14 16 28C16 40 6 43 0 43C-6 43 -16 40 -16 28C-16 14 -5 6 0 0Z",olive="M0 0C8 4 10 22 0 28C-10 22 -8 4 0 0Z")
    return g(path("M0 -14V2",stroke=L,w=w*1.3)+path(D[k],c,L,w)+path("M-8 14C-10 20 -9 26 -6 30",stroke=h,w=w*1.4,op=0.8),f"translate({f(x)} {f(y)}) scale({f2(s)})")
def bough(T,seed=1,n=5,ln=430,load=True,bend=70,kinds=("pom","pear","apple","fig","olive")):
    """Branch growing from (0,0) to the left and down, laden with fruit."""
    r=random.Random(seed); P=[(0,0),(-ln*0.3,bend*0.1),(-ln*0.62,bend*0.45),(-ln,bend)]; at=lambda t: tuple(lerp(P[int(min(2,t*3))][i],P[int(min(2,t*3))+1][i],t*3-int(min(2,t*3))) for i in(0,1)); wd=T.d if T.name!="colour" else "#5b3d26"
    o=path(smooth(P,False),stroke=T.l,w=25)+path(smooth(P,False),stroke=wd,w=18)+path(smooth([add(p,(0,-3)) for p in P],False),stroke=T.l,w=1.6,op=0.6)
    for i in range(n*2+1):
        t=0.12+0.88*i/(n*2); x,y=at(t); up=i%2; a=-150+r.uniform(-16,16) if up else 118+r.uniform(-14,14); l=r.uniform(60,100); q=(x+l*math.cos(math.radians(a)),y+l*math.sin(math.radians(a))); o+=path(f"M{f(x)} {f(y)}Q{f((x+q[0])/2-10)} {f((y+q[1])/2)} {f(q[0])} {f(q[1])}",stroke=T.l,w=8)+path(f"M{f(x)} {f(y)}Q{f((x+q[0])/2-10)} {f((y+q[1])/2)} {f(q[0])} {f(q[1])}",stroke=wd,w=4.6)
        for j in range(4): u=0.35+j*0.22; o+=leaf(lerp(x,q[0],u),lerp(y,q[1],u),a+(38 if j%2 else -38)+r.uniform(-12,12),r.uniform(40,56),r.uniform(12,17),r.choice([T.leaf,mix(T.leaf,"#1e2f22",0.25),mix(T.leaf,"#e9d98a",0.25)]) if T.name=="colour" else T.leaf,T.l,1.8)
        if load and not up: o+=fruit(kinds[(i//2)%len(kinds)],q[0],q[1]+8,1.25,T)
    return o
def trunk(T,h=900,w=74,seed=2):
    r=random.Random(seed); c=T.d if T.name!="colour" else "#5b3d26"; d=f"M{-w*0.6} 0C{-w*0.2} {-h*0.2} {-w*0.6} {-h*0.5} {-w*0.32} {-h}H{w*0.32}C{w*0.5} {-h*0.6} {w*0.1} {-h*0.3} {w*0.8} 0Z"; return path(d,c,T.l,6)+clip(d,"".join(path(f"M{f(r.uniform(-w,w))} {f(-h*r.random())}q{f(r.uniform(-12,12))} {f(-h*0.07)} {f(r.uniform(-6,6))} {f(-h*0.14)}",stroke=T.l,w=2.6,op=0.55) for _ in range(34)))
def crag(P,c,seed=1,ln=INK,w=5,dk=None,light=None,n=26,smooth_=False):
    """Cliff: a jagged outline with facets lit from the upper left and engraved strata."""
    r=random.Random(seed); d=smooth(P,True,0.4) if smooth_ else "M"+"L".join(f"{f(x)} {f(y)}" for x,y in P)+"Z"; xs=[p[0] for p in P]; ys=[p[1] for p in P]; x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys); dk=dk or mix(c,"#0c0e14",0.4); light=light or mix(c,"#fff3d8",0.3); b=""
    for _ in range(n):
        x,y=r.uniform(x0,x1),r.uniform(y0,y1); h=r.uniform(0.10,0.26)*(y1-y0); a=r.uniform(30,86); b+=poly([(x,y),(x+a*0.5,y+h*0.3),(x+a*0.3,y+h),(x-a*0.24,y+h*0.62)],dk if r.random()<0.6 else light,round(r.uniform(0.25,0.55),2))+line(f"M{f(x)} {f(y)}L{f(x+a*0.3)} {f(y+h)}l{f(r.uniform(-14,18))} {f(h*0.3)}",w*0.4,ln,0.6)
    b+="".join(line(f"M{f(x)} {f(y)}l{f(r.uniform(16,60))} {f(r.uniform(4,20))}",w*0.32,ln,0.5) for x,y in [(r.uniform(x0,x1),r.uniform(y0,y1)) for _ in range(n*2)])
    return path(d,c)+clip(d,b)+path(d,"none",ln,w)
def swell(w,y,h,cols,ln,seed=1,rows=6,amp=16,L=130,foam=None,x0=0,op=1):
    """Rows of engraved waves from the horizon (small) to the viewer (large)."""
    r=random.Random(seed); o=""
    for i in range(rows):
        t=i/max(1,rows-1); yy=y+h*t**1.35; a=amp*(0.25+0.95*t); l=L*(0.45+0.9*t); x=x0-l*r.random()*1.0-l; d=f"M{f(x)} {f(yy)}"; cr=""
        while x<w+l: d+=f"C{f(x+l*0.3)} {f(yy-a)} {f(x+l*0.55)} {f(yy-a*1.5)} {f(x+l*0.72)} {f(yy-a*0.7)}C{f(x+l*0.8)} {f(yy-a*0.2)} {f(x+l*0.9)} {f(yy)} {f(x+l)} {f(yy)}"; cr+=f"M{f(x+l*0.34)} {f(yy-a*0.55)}q{f(l*0.18)} {f(-a*0.5)} {f(l*0.32)} {f(a*0.05)}M{f(x+l*0.2)} {f(yy+a*0.5)}q{f(l*0.2)} {f(-a*0.35)} {f(l*0.42)} {f(a*0.1)}"; x+=l
        c=mix(cols[0],cols[1],t); o+=path(d+f"L{f(w+l)} {f(y+h+400)}H{f(x0-2*l)}Z",c,ln,1.4+2.6*t,op)+line(cr,1+1.8*t,foam or mix(c,"#ffffff",0.5),0.7)
    return o
def rays_(x,y,r0,r1,n,c,op=0.35,w=3): return "".join(line(f"M{f(x+r0*math.cos(a))} {f(y+r0*math.sin(a))}L{f(x+(r1 if i%2 else r1*0.8)*math.cos(a))} {f(y+(r1 if i%2 else r1*0.8)*math.sin(a))}",w,c,op) for i,a in enumerate([TAU*i/n for i in range(n)]))
def gust(x,y,s,c=CREAM,op=0.8,w=5): return g(line("M0 0C80 -30 170 -30 230 10C262 34 244 72 212 66C190 60 196 34 216 38M20 40C90 16 150 20 196 44M-30 80C60 60 140 60 214 96C240 112 226 138 204 130",w,c,op),f"translate({f(x)} {f(y)}) scale({f2(s)})")
def feather(x,y,a,s,T,c=None): return g(path("M0 0C14 -16 60 -20 96 -4C66 12 22 14 0 0Z",c or T.white,T.l,3)+line("M-14 3L82 -3M22 -10l10 6M40 -13l10 8M58 -12l8 7M26 8l12 -6M46 8l10 -7",1.8,T.l,0.7),f"translate({f(x)} {f(y)}) rotate({f(a)}) scale({f2(s)})")
def smoke(x,y,s,c,op=0.5,seed=1,n=9):
    """Soft vapour with a few fine curls."""
    r=random.Random(seed); u,d=rad([(0,c,op),(0.5,c,op*0.4),(1,c,0)]); o=d+"".join(f'<ellipse cx="{f(x+r.uniform(-50,50)*s)}" cy="{f(y-r.uniform(0,150)*s)}" rx="{f(r.uniform(30,62)*s)}" ry="{f(r.uniform(16,34)*s)}" fill="{u}"/>' for _ in range(n))
    return o+"".join(line(f"M{f(x+q*s)} {f(y)}c{f(-k*26*s)} {f(-34*s)} {f(k*34*s)} {f(-66*s)} {f(k*6*s)} {f(-104*s)}c{f(-k*20*s)} {f(-26*s)} {f(-k*30*s)} {f(-10*s)} {f(-k*16*s)} {f(6*s)}",2.6*s,c,0.75) for q,k in((-36,1),(-8,-1),(20,1),(42,-1)))
def cave(w,h,hole,cols,seed=1,rings=5,ln=INK,j=0.07):
    """Tunnel seen from inside: jagged rings of rock around a hole (cx,cy,rx,ry), darkest near the viewer."""
    r=random.Random(seed); cx,cy,rx,ry=hole; o=""
    for i in range(rings):
        t=i/(rings-1) if rings>1 else 1; k=1+t*1.9; P=[(cx+rx*k*(1+r.uniform(-j,j))*math.cos(a)*1.0,cy+ry*k*(1+r.uniform(-j,j))*math.sin(a)) for a in [TAU*q/22 for q in range(22)]]; d="M"+"L".join(f"{f(x)} {f(y)}" for x,y in P)+"Z"
        o+=f'<path fill-rule="evenodd" d="M-60 -60H{w+60}V{h+60}H-60Z{d}" fill="{mix(cols[0],cols[1],t)}" stroke="{ln}" stroke-width="{f(2+3*t)}"/>'+"".join(line(f"M{f(x)} {f(y)}L{f(cx+(x-cx)*q)} {f(cy+(y-cy)*q+r.uniform(-8,8))}",1.6+t*1.4,ln,0.45) for (x,y) in P for q in [1+r.uniform(0.06,0.24)])
    return o
def peaks(w,y,seed,c,snow=None,ln=None,n=7,h=(120,300),base=2000,x0=-60):
    r=random.Random(seed); o=""; W=(w+120)/n
    for i in sorted(range(n),key=lambda i:r.random()):
        x=x0+(i+0.5)*W+r.uniform(-0.2,0.2)*W; H=r.uniform(*h); a=W*r.uniform(0.85,1.25); o+=poly([(x-a,y+20),(x-a*0.42,y-H*0.52),(x,y-H),(x+a*0.3,y-H*0.62),(x+a,y+20)],c,1,f'stroke="{ln or c}" stroke-width="3" stroke-linejoin="round"')+poly([(x,y-H),(x+a*0.3,y-H*0.62),(x+a,y+20),(x+a*0.12,y+20),(x-a*0.05,y-H*0.4)],mix(c,"#0a0d16",0.35),0.6)
        if snow: o+=poly([(x-a*0.2,y-H*0.76),(x,y-H),(x+a*0.15,y-H*0.8),(x+a*0.06,y-H*0.7),(x,y-H*0.78),(x-a*0.08,y-H*0.66)],snow,0.92)
    return o+rect(x0,y+16,w+120,base-y,c)
STARS={"bear":[(0,0),(40,14),(74,34),(112,46),(122,92),(176,86),(180,38),(112,46)],"pleiades":[(0,0),(14,-12),(28,-4),(24,12),(10,14),(40,10),(52,14)]}
def constel(k,x,y,s,c="#fdf1c8",lines=True): P=[(x+a*s,y+b*s) for a,b in STARS[k]]; return (line("M"+"L".join(f"{f(a)} {f(b)}" for a,b in P),1.6,c,0.4) if lines else "")+"".join(circle(a,b,3.4,c)+circle(a,b,9,c,0.18) for a,b in dict.fromkeys(P))
# ---------------- ships ----------------
HULL="M-300 -58C-334 -120 -344 -196 -286 -238C-300 -186 -282 -126 -236 -90C-90 -76 90 -76 206 -92C244 -98 262 -122 270 -164L292 -160C294 -112 290 -76 284 -44L346 -14L336 6L264 8C196 38 -160 42 -232 12C-272 -6 -290 -28 -300 -58Z"
PCELLS=[(i,j) for i in range(5) for j in range(13)]
def plank_order(seed=4): o=PCELLS[:]; random.Random(seed).shuffle(o); return o
def pcell(T,i,j,c,worn):
    x=-350+j*56+(28 if i%2 else 0); y=lambda q: -92+i*25-0.00022*q*q*(1 if i<3 else -0.4); x2=x+56
    return f'<path d="M{x} {f(y(x))}L{x2} {f(y(x2))}V{f(y(x2)+26)}L{x} {f(y(x)+26)}Z" fill="{c}" stroke="{T.l}" stroke-width="2.4"/>'+circle(x+6,y(x)+13,1.8,T.l)+circle(x2-6,y(x2)+13,1.8,T.l)+(line(f"M{x+8} {f(y(x)+9)}q18 4 34 0M{x+16} {f(y(x)+18)}q12 -3 26 1",1.4,T.l,0.55) if worn else "")
def planks(T,k=0.0,old=None,new=None,seed=4):
    """Hull boards in five strakes. k: share that has been replaced with new wood."""
    N=set(plank_order(seed)[:round(k*len(PCELLS))]); old=old or mix(T.d,"#1a120c",0.35); new=new or T.d2
    return "".join(pcell(T,i,j,new if (i,j) in N else mix(old,"#8a6b4a",0.12*((i*7+j*3)%4)),(i,j) not in N) for i,j in PCELLS)
def galley(T,k=None,sail="full",oars=True,crew=6,mast=True,sailc=None,stripe=None,old=None,new=None,bound=None,keel=False,seed=4,emblem=""):
    """Oared ship facing right. Origin amidships on the waterline, about 640 long."""
    sc=sailc or T.white; o=""
    if mast:
        o+=path("M0 -70V-470",stroke=T.l,w=17)+path("M0 -70V-470",stroke=T.d,w=11)+line("M0 -466L-280 -214M0 -466L270 -150",2.6,T.l if T.name in("colour","white") else T.d,0.8)
        if sail=="full":
            d="M-168 -430C-60 -444 60 -444 168 -430C196 -350 186 -250 150 -186C60 -214 -70 -214 -148 -186C-116 -260 -122 -360 -168 -430Z"; o+=path(d,sc,T.l,4)+clip(d,"".join(rect(-240,-430+i*62,480,20,stripe,0,0.85) for i in range(4)) if stripe else "")+emblem+"".join(line(f"M{x} -436C{x+26} -360 {x+22} -270 {x} -206",2,T.l,0.4) for x in(-110,-55,0,55,110))
        elif sail=="furled": o+=path(sm([(-170,-428),(-90,-412),(0,-420),(90,-410),(170,-428),(90,-440),(0,-444),(-90,-440)]),sc,T.l,3.4)+"".join(line(f"M{x} -442l4 32",3,T.l) for x in range(-140,150,40))
        o+=path("M-182 -434H182",stroke=T.l,w=12)+path("M-182 -434H182",stroke=T.d,w=7)
        if bound: o+=g(bound+"".join(path(f"M-9 {y}Q2 {y+5} 11 {y-2}",stroke=T.l,w=2.6)+path(f"M-9 {y}Q2 {y+5} 11 {y-2}",stroke=T.white,w=1.5) for y in(-70,-64,-58,-30,-25)),"translate(3 -72) scale(2.05)")
    for i in range(crew): o+=g(T.man(dict(hip=(0,-52),lean=26,a1=(62,8),a2=(56,10),foot1=(6,0),foot2=(-5,0)),beard=i%2==0,cracks=False,hair=T.hair),f"translate({f(-196+i*(330/max(1,crew-1)))} 6) scale(1.34)")
    o+=path(HULL,T.d,T.l,5)+(clip(HULL,planks(T,k,old,new,seed)) if k is not None else clip(HULL,"".join(line(f"M-350 {y+12}C-100 {y+24} 100 {y+24} 350 {y-10}",2.4,T.l,0.7) for y in(-70,-46,-22,2))+path("M-350 -80C-100 -62 100 -62 350 -96",stroke=T.red,w=15)))+path(HULL,"none",T.l,5)
    o+=path(sm([(226,-44),(246,-56),(268,-42),(246,-32)]),T.white,T.l,3)+circle(248,-44,6.5,T.l)
    if keel: o+="".join(path(f"M{x} 26L{x-16} 88H{x+18}Z",T.d,T.l,3.4) for x in(-200,-100,0,100,200))+rect(-270,86,560,14,T.d,3,1,f'stroke="{T.l}" stroke-width="3"')
    if oars: ow=T.d if T.name!="colour" else WOOD_L; o+="".join(path(f"M{x} -56L{x-74} 62",stroke=T.l,w=8)+path(f"M{x} -56L{x-74} 62",stroke=ow,w=4.6)+path(sm([(x-66,48),(x-60,66),(x-84,98),(x-96,88)]),ow,T.l,2.4) for x in range(-170,200,44))
    return o
def raft(T): return "".join(path(f"M-120 {y}H124",stroke=T.l,w=17)+path(f"M-120 {y}H124",stroke=T.d2,w=12) for y in(-8,4))+line("M-70 -16V14M0 -16V14M76 -16V14",5,T.l)+path("M20 -14V-210",stroke=T.l,w=11)+path("M20 -14V-210",stroke=T.d,w=7)+path("M20 -200C80 -176 96 -110 74 -52C50 -66 34 -62 20 -58Z",T.white,T.l,3.4)
def ferry(T,s=1.0): return g(boat(0,0,1,T.d,T.l,T.red,T.white),f"scale({s})")
# ---------------- people and creatures ----------------
def helm(H,T,crest=None,open_=False):
    if not open_: return SA.helmet(H,T.d if T.name!="colour" else "#9a7434",T.l,crest or T.red)
    c,a=H["c"],H["a"]; m=1 if H["eye"][2][0]>H["eye"][0][0] else -1; Q=lambda P:[add(c,rot((x*m,y),a)) for x,y in P]; cr=Q([(6,-10),(1,-15),(-6,-15),(-12,-10),(-15,0),(-15,12),(-12,12),(-10,2),(-7,-5),(-2,-9)])
    return path(sm(cr),crest or T.red,T.l,T.w)+"".join(path(f"M{f2(cr[i][0])} {f2(cr[i][1])}L{f2(cr[j][0])} {f2(cr[j][1])}",stroke=T.l,w=0.45) for i,j in((1,9),(2,8),(3,7),(4,6)))+path(sm(Q([(6.0,-3.4),(5.6,-7),(0,-9.4),(-5.6,-7),(-7.6,0),(-7.2,5.4),(-5,5),(-3.4,-0.6),(1.6,-3)])),T.gold if T.name in("colour","white") else T.d,T.l,T.w*1.2)
SPEAR=lambda T,x,y0=0,y1=-120: staff(x,y0,y1,T.d,"spear",T.l)
def athena(T,hand=None,h2=(-16,-58),**k):
    p={**CALM,"hand1":hand or (24,-74),"grip1":"fist","hand2":h2,"grip":"fist",**k}; H=head_paths(skeleton(p),True); S=skeleton(p); ae=path(sm([add(S["neck"],q) for q in((-7,2),(-10,12),(-8,22),(0,25),(8,21),(9,10),(5,2))]),T.gold,T.l,T.w)+"".join(path(f"M{f2(S['neck'][0]+x)} {f2(S['neck'][1]+20)}q3 3 0 6q-3 2 0 4",stroke=T.l,w=0.8) for x in(-7,-2.5,2,6))+circle(S["neck"][0],S["neck"][1]+13,3,T.white,1,f'stroke="{T.l}" stroke-width="0.5"')
    return T.rob(p,female=True,robe=T.white if T.name!="red" else T.robe,over=T.over if T.name!="colour" else "#2f5d7a",mantle=False,crown=lambda H: helm(H,T,open_=True),pattern="dots",front=ae)
def snakes(H,T,n=6,c=None):
    r=random.Random(3); o=""; m=1 if H["eye"][2][0]>H["eye"][0][0] else -1
    for i in range(n): a=math.radians(-60-i*150/(n-1)) if m>0 else math.radians(-120+i*150/(n-1)); x,y=H["c"][0]+6*math.cos(a),H["c"][1]+6*math.sin(a); d=(math.cos(a),math.sin(a)); q=(-d[1],d[0]); P=[(x+d[0]*t*3.4+q[0]*1.7*math.sin(t*2.1+i),y+d[1]*t*3.4+q[1]*1.7*math.sin(t*2.1+i)) for t in range(5)]; o+=path(smooth(P,False,1.0,f2),stroke=T.l,w=2.3)+path(smooth(P,False,1.0,f2),stroke=c or (T.leaf if T.name=="colour" else T.white),w=1.2)+circle(P[-1][0],P[-1][1],1.1,c or (T.leaf if T.name=="colour" else T.white),1,f'stroke="{T.l}" stroke-width="0.4"')
    return o
def torch(T,x,y,ang=0,s=1.0,lit=True): return g(path("M-2 0L-3.4 -24H3.4L2 0Z",T.d2,T.l,0.7)+path("M-3 -18H3M-2.6 -11H2.6",stroke=T.l,w=0.7)+(path("M-4 -24C-9 -34 -3 -38 -1 -48C3 -42 8 -36 5 -24Z",T.red if T.name!="colour" else "#dd5a20",T.l if T.name!="colour" else "none",0.5)+path("M-2 -24C-5 -31 0 -34 1 -40C4 -34 5 -30 3 -24Z",T.gold if T.name!="colour" else "#ffd67a") if lit else ""),f"translate({f2(x)} {f2(y)}) rotate({ang}) scale({s})")
def fury(T,run=True,arm="torch",c="#3b3550",flap=0):
    p=dict(hip=(0,-50),lean=16 if run else 4,head=-4,foot1=(20,0) if run else (6,0),foot2=(-20,0) if run else (-5,0),fa2=22 if run else 0,hand1=(33,-82),hd1=-10,hand2=(28,-60),grip="fist"); S=skeleton(p); h=S["wr1"]
    b=wing((-3,-74),0.8,T.d if T.name!="colour" else "#4a4262",T.l,T.acc if T.name!="colour" else "#6a5f86",T.white if T.name!="colour" else "#a79dbb",ang=-6+flap,n=6)
    fr=(torch(T,h[0]+2,h[1]+3,24,0.72) if arm=="torch" else path(smooth([(h[0]-3,h[1]+4),(h[0]+4,h[1]-3),(h[0]+10,h[1]+2),(h[0]+16,h[1]-4),(h[0]+22,h[1]-1)],False,1,f2),stroke=T.l,w=3)+path(smooth([(h[0]-3,h[1]+4),(h[0]+4,h[1]-3),(h[0]+10,h[1]+2),(h[0]+16,h[1]-4),(h[0]+22,h[1]-1)],False,1,f2),stroke=T.leaf if T.name=="colour" else T.white,w=1.7))
    return T.rob(p,female=True,robe=c if T.name=="colour" else T.robe,over=T.over if T.name!="colour" else "#7a2a2e",mantle=False,skin="#c9c7b4" if T.name=="colour" else None,back=b,front=fr,crown=lambda H: snakes(H,T),pattern="plain")
def siren(T,song="lyre",c="#b4673a"):
    p=dict(hip=(-2,-48),lean=6,head=-14); S=skeleton(p); body=[(5,-80),(13,-68),(15,-52),(6,-36),(-12,-29),(-34,-28),(-62,-12),(-52,-32),(-30,-52),(-10,-70)]; bc=T.d if T.name!="colour" else c
    o="".join(path(f"M{x} -34L{x+4} -14L{x+1} -2",stroke=T.l,w=4.6)+path(f"M{x} -34L{x+4} -14L{x+1} -2",stroke=T.gold if T.name=="colour" else T.d,w=2.8)+path(f"M{x+1} -2l9 2M{x+1} -2l5 3M{x+1} -2l-6 2",stroke=T.l,w=2) for x in(-8,2))
    o+="".join(leaf(-44-i*3,-26+i*4,164-i*10,30,4,T.red if i%2 else bc,T.l,0.8) for i in range(4))+path(sm(body),bc,T.l,T.w*2)
    r=random.Random(2); o+=clip(sm(body),"".join(path(f"M{f2(x)} {f2(y)}q3 4 6 0",stroke=T.l,w=0.7,op=0.8) for x,y in [(lerp(-30,12,(i%7)/6),-70+(i//7)*6.4) for i in range(49)]))
    o+=g(bust(p,T,True,False),"translate(4 0)")+wing((2,-62),0.72,bc,T.l,T.red,T.white,ang=30,n=7)
    if song=="lyre": o+=lyre(23,-58,0.9,8,T.gold if T.name=="colour" else T.d,T.l,T.white)
    if song=="pipes": q=head_paths(S)["mouth"][0]; o+=path(f"M{f2(q[0]+5)} {f2(q[1])}l22 8M{f2(q[0]+5)} {f2(q[1])}l22 2",stroke=T.l,w=2.6)+path(f"M{f2(q[0]+5)} {f2(q[1])}l22 8M{f2(q[0]+5)} {f2(q[1])}l22 2",stroke=T.gold if T.name=="colour" else T.white,w=1.5)
    return o
def giant(T,p,eye=True,**k):
    """Polyphemus: a big figure with one round eye in the brow."""
    H=head_paths(skeleton(p)); c,a=H["c"],H["a"]; q=add(c,rot((3.0,-2.2),a)); return T.man(p,**k)+(circle(q[0],q[1],3.0,T.white,1,f'stroke="{T.l}" stroke-width="0.7"')+circle(q[0]+0.8,q[1],1.3,T.l) if eye else "")
def soul(T,op=1.0,h=1.0,arm=False,seed=1,c="#b9cbd0"):
    """A shade: hooded, without features."""
    r=random.Random(seed); k=r.uniform(-3,3); d=f"M{-9+k*0.2} 0C-14 -30 -13 -52 -9 -66C-9 -84 -4 -92 3 -92C10 -91 12 -84 10 -76C14 -62 14 -30 {13+k*0.3} 0Q8 -4 4 0T-4 0Z"; cc=c if T.name in("colour","sil") else T.white if T.name!="white" else "#d7d3c2"
    a=path("M8 -60C16 -62 22 -66 28 -68L29 -65C24 -60 16 -55 8 -52Z",cc,T.l,0.8) if arm else ""; return ghost(g(a+path(d,cc,T.l,0.9)+path("M4 -84C9 -84 9 -76 6 -72C3 -73 2 -80 4 -84Z",mix(cc,"#0c141a",0.55) if T.name=="colour" else T.l,op=0.8)+path("M-4 -64C-7 -40 -6 -20 -5 -4M2 -62C2 -40 3 -20 3 -4M7 -62C9 -40 9 -20 9 -5",stroke=T.l,w=0.6,op=0.6),f"scale({h})"),op)
def daedal_wing(T,o,s=1.0,flip=1,ang=0): return wing(o,s,T.white if T.name=="colour" else T.d,T.l,"#d9c9a3" if T.name=="colour" else T.acc,T.gold if T.name=="colour" else T.white,flip,ang,9)
# ---------------- buildings and gear ----------------
def temple(T,n=6,ped=True,c=None): c=c or T.white; ln=T.l if T.name in("colour","white") else GLOSS; W=n*22; return g("".join(path(f"M{-W/2+11+i*22-6} 0L{-W/2+11+i*22-4.6} -78H{-W/2+11+i*22+4.6}L{-W/2+11+i*22+6} 0Z",c,ln,1.6)+line(f"M{-W/2+11+i*22-1.4} -76V-2M{-W/2+11+i*22+2} -76V-2",0.8,ln,0.6)+rect(-W/2+11+i*22-7.5,-83,15,5,c,1,1,f'stroke="{ln}" stroke-width="1.4"') for i in range(n))+rect(-W/2-4,-97,W+8,14,c,0,1,f'stroke="{ln}" stroke-width="1.8"')+"".join(rect(-W/2+i*11,-95,5,10,T.red) for i in range(n*2+1))+(poly([(-W/2-9,-97),(W/2+9,-97),(0,-97-W*0.24)],T.red if T.name!="colour" else mix(c,T.red,0.25),1,f'stroke="{ln}" stroke-width="2" stroke-linejoin="round"') if ped else "")+rect(-W/2-6,0,W+12,6,c,0,1,f'stroke="{ln}" stroke-width="1.6"')+rect(-W/2-12,6,W+24,7,c,0,1,f'stroke="{ln}" stroke-width="1.6"'))
def wall(T,x,y,w,h,seed=1,c=None,merlon=34,crenel=True):
    c=c or T.stone; r=random.Random(seed); d=f"M{f(x)} {f(y)}V{f(y-h)}"
    if crenel:
        n=max(1,round(w/(merlon*1.8))); u=w/n
        for i in range(n): d+=f"H{f(x+i*u+u*0.55)}v{f(merlon*0.8)}H{f(x+(i+1)*u)}v{f(-merlon*0.8 if i<n-1 else 0)}"
    else: d+=f"H{f(x+w)}"
    d+=f"V{f(y)}Z"; b=""; yy=y-h+merlon*0.8; i=0
    while yy<y:
        b+=line(f"M{f(x)} {f(yy)}H{f(x+w)}",2,T.l,0.55); xx=x-r.uniform(0,50)
        while xx<x+w: xx+=r.uniform(46,86); b+=line(f"M{f(xx)} {f(yy)}v34",2,T.l,0.55)+(rect(xx-40,yy+3,34,28,T.l,0,0.12) if r.random()<0.25 else "")
        yy+=34; i+=1
    return path(d,c)+clip(d,b)+path(d,"none",T.l,4.5)
def gate(T,x,y,w,h,open_=0.0,c=None,wood=None,inner=None):
    """Double door in a stone frame. open_: 0 closed, 1 wide open."""
    c=c or T.stone; wd=wood or T.d; o=shp(rr(x-w*0.66,y-h*1.2,w*1.32,h*1.2,2),c,4.5,T.l)+rect(x-w/2,y-h,w,h,inner or T.l)
    for s in(-1,1):
        lw=w/2*(1-open_*0.72); x0=x+s*w/2; P=[(x0,y-h),(x0-s*lw,y-h+open_*h*0.09),(x0-s*lw,y-open_*h*0.05),(x0,y)]; d="M"+"L".join(f"{f(a)} {f(b)}" for a,b in P)+"Z"; o+=path(d,wd,T.l,4)+clip(d,"".join(line(f"M{f(x0-s*lw*k)} {f(y-h)}V{f(y)}",2.2,T.l,0.7) for k in(0.25,0.5,0.75))+"".join(rect(min(x0,x0-s*lw),y-h*k,lw,h*0.045,T.gold,0,1,f'stroke="{T.l}" stroke-width="1.6"')+"".join(circle(x0-s*lw*q,y-h*k+h*0.022,3,T.l) for q in(0.15,0.4,0.65,0.88)) for k in(0.86,0.52,0.18)))
    return o+shp(rr(x-w*0.74,y-h*1.27,w*1.48,h*0.09,2),c,4,T.l)
def loom(T,done=0.6,ravel=False,w=300,h=430,seed=2,day=True):
    """Warp-weighted loom, origin at the middle of its foot. The cloth is woven from the top down. ravel: pulled threads hang from its lower edge."""
    wd=T.d; r=random.Random(seed); cl=T.white if T.name!="red" else T.fskin; ln=T.l; top=-h+40; ch=(h-130)*done; o=path(f"M{-w/2-20} 0L{-w/2-8} {-h}M{w/2+20} 0L{w/2+8} {-h}",stroke=ln,w=22)+path(f"M{-w/2-20} 0L{-w/2-8} {-h}M{w/2+20} 0L{w/2+8} {-h}",stroke=wd,w=15)
    thr=T.white if T.name=="red" else "#d6c08e" if T.name=="colour" else ln; o+="".join(line(f"M{f(-w/2+10+i*(w-20)/29)} {f(top)}V-64",1.5,thr if T.name!="black" else T.d,0.85) for i in range(30))
    for i in range(10): x=-w/2+15+i*(w-30)/9; o+=path(f"M{f(x)} -66L{f(x-9)} -42H{f(x+9)}Z",T.red if T.name!="colour" else CLAY,ln,2.4)
    d=f"M{-w/2+8} {top}H{w/2-8}V{f(top+ch)}H{-w/2+8}Z"; pat=rect(-w/2,top,w,ch,cl); y=top+8; k=0; mk=ln if T.name!="black" else GLOSS
    while y<top+ch-10:
        z=k%5; H_=[20,34,12,46,12][z]
        if z==0: pat+=rect(-w/2,y,w,20,T.red if T.name!="colour" else "#8c2a3a")
        elif z==1: pat+=meander(-w/2+8,y+5,w-16,24,mk if T.name!="colour" else "#27466b",th=3.4)
        elif z==3: pat+="".join(g(path("M-15 4C-17 -4 -16 -9 -12 -12L-12 -4H10C13 -6 14 -9 14 -12L16 -4L20 0L13 4ZM0 -4V-24M-8 -23C0 -26 6 -24 9 -22L7 -9C1 -12 -4 -12 -8 -9Z",T.red if j%2 and T.name!="colour" else (mk if T.name!="colour" else ["#27466b","#8c2a3a"][j%2]),"none",1),f"translate({f(-w/2+34+j*(w-68)/5)} {f(y+32)})") for j in range(6))
        else: pat+="".join(circle(-w/2+14+j*(w-28)/18,y+6,3.2,T.gold if T.name!="red" else mk) for j in range(19))
        y+=H_; k+=1
    o+=clip(d,pat)+path(d,"none",ln,3.4)
    if ravel: o+="".join(line(f"M{f(x)} {f(top+ch)}c{f(r.uniform(-30,30))} 30 {f(r.uniform(-40,60))} 60 {f(r.uniform(-20,80))} {f(r.uniform(90,170))}",2.8,r.choice([cl,T.red if T.name!="colour" else "#8c2a3a",T.gold]),0.95) for x in [-w/2+12+i*(w-24)/13 for i in range(14)])
    return o+path(f"M{-w/2-34} {-h+22}H{w/2+34}",stroke=ln,w=24)+path(f"M{-w/2-34} {-h+22}H{w/2+34}",stroke=wd,w=17)+path(f"M{-w/2-16} -96H{w/2+16}",stroke=ln,w=9)+path(f"M{-w/2-16} -96H{w/2+16}",stroke=T.d2,w=5)
HORSE="M92 262C92 214 130 190 186 190C236 194 268 196 300 178C322 140 336 86 372 48L378 14L394 40C420 48 444 86 474 118C484 132 476 156 458 160C446 164 436 160 428 150C416 150 410 152 404 158C408 210 408 250 390 288C384 306 372 316 356 320L150 326C116 320 92 300 92 262Z"
def horse(T,cut=False,wheels=True,hatch=False,wood=None,men=5,seed=3):
    """The wooden horse on its wheeled platform, facing right, 500 wide, feet of the platform on y=540. cut: the side is open and the soldiers show."""
    c=wood or (T.d if T.name!="colour" else "#a9713f"); dk=mix(c,"#1a0f08",0.35) if T.name=="colour" else c; r=random.Random(seed); o=""
    leg=lambda x,l,cc: path(f"M{x} 290L{x+l*0.3} 392L{x+l} 474H{x+l+34}L{x+l*0.3+38} 392L{x+62} 290Z",cc,T.l,5)+line(f"M{x+22} 330L{x+l*0.3+18} 396L{x+l+16} 470",2.2,T.l,0.6)
    o+=leg(150,16,dk)+leg(286,20,dk)
    o+=path(sm([(98,232),(66,238),(44,290),(40,372),(62,420),(70,370),(74,310),(100,280)]),dk if T.name=="colour" else T.red,T.l,4)+"".join(line(f"M{60+i*8} {262+i*4}C{50+i*7} 310 {50+i*6} 350 {58+i*3} 396",2,T.l,0.7) for i in range(3))
    o+=path(HORSE,c); b="".join(line(f"M60 {y}C180 {y-10} 300 {y+8} 420 {y-20}",2.6,T.l,0.75) for y in range(206,330,22))+"".join(line(f"M{x} {200+((x//40)%2)*22}v22M{x+18} {244+((x//40)%2)*22}v22",2.4,T.l,0.7) for x in range(110,390,40))+"".join(line(f"M{310+i*20} {190-i*26}L{404+i*8} {170-i*18}",2.4,T.l,0.7) for i in range(5)); o+=clip(HORSE,b)
    if cut:
        d="M126 252C130 214 180 210 230 210C290 212 340 204 374 206C396 232 388 280 362 300C290 308 200 312 150 306C130 296 124 276 126 252Z"; u,df=rad([(0,"#ffd98a",1),(0.6,"#c9772f",1),(1,"#4a2412",1)],0.5,0.6,0.7); inn=(df+path(d,u)) if T.name=="colour" else path(d,T.bg); mm=""
        for i in range(men): p=dict(hip=(0,-22),lean=22,bend=3,head=-4,foot1=(16,0),foot2=(4,0),hand1=(18,-44),grip="fist",hand2=(20,-30)); q=skeleton(p); mm+=g(SPEAR(T,17,-6,-62)+T.man(p,front=helm(head_paths(q),T,crest=[T.red,"#2f5d7a",T.gold][i%3] if T.name=="colour" else None),beard=False,cracks=False,cloth="loin"),f"translate({f(150+i*(206/(men-1)))} 306) scale(1.28)")
        o+=clip(d,inn+mm)+path(d,"none",T.l,6)
    if hatch: o+=path("M196 236H268V298H196Z",T.l)+path("M196 298L186 366H258L268 298Z",c,T.l,4)
    o+=path(HORSE,"none",T.l,6)
    P=[(304,176),(322,138),(342,90),(372,46)]
    for i in range(9): t=i/8; j=min(2,int(t*3)); u=t*3-j; x,y=lerp(P[j][0],P[j+1][0],u),lerp(P[j][1],P[j+1][1],u); o+=path(f"M{f(x+10)} {f(y+8)}L{f(x-30)} {f(y-8)}L{f(x-6)} {f(y-22)}L{f(x+18)} {f(y-12)}Z",T.red,T.l,3)
    o+=path(sm([(404,74),(418,66),(432,80),(416,86)]),T.white,T.l,2.6)+circle(419,77,4.5,T.l)+circle(464,134,3.6,T.l)+line("M474 146L448 142",2.6,T.l)+path("M428 150L404 62M432 104L470 112",stroke=T.l,w=8)+path("M428 150L404 62M432 104L470 112",stroke=T.gold,w=4.6)
    o+=leg(118,-10,c)+leg(318,6,c)+path("M74 474H452V500H74Z",c,T.l,5)+line("M84 487H440",2,T.l,0.6)
    if wheels: o+="".join(circle(x,508,31,c,1,f'stroke="{T.l}" stroke-width="5"')+"".join(line(f"M{f(x-27*math.cos(a))} {f(508-27*math.sin(a))}L{f(x+27*math.cos(a))} {f(508+27*math.sin(a))}",4,T.l) for a in(0.4,1.45,2.5))+circle(x,508,8,T.gold,1,f'stroke="{T.l}" stroke-width="3"') for x in(130,396))
    return o
def urn(T,x,y,s,c=None,lid=False): c=c or T.gold; return g(path("M-34 0H34L26 -10C44 -34 58 -70 52 -104C48 -122 36 -130 30 -136H-30C-36 -130 -48 -122 -52 -104C-58 -70 -44 -34 -26 -10Z",c,T.l,5)+path("M-38 -136H38V-150H-38Z",c,T.l,5)+path("M-52 -100C-84 -104 -84 -60 -50 -62M52 -100C84 -104 84 -60 50 -62",stroke=T.l,w=8)+path("M-52 -100C-84 -104 -84 -60 -50 -62M52 -100C84 -104 84 -60 50 -62",stroke=c,w=3.6)+line("M-54 -84H54M-48 -52H48",3,T.l,0.7)+path("M-26 -114C-30 -90 -26 -60 -18 -40",stroke=T.white,w=5,op=0.55),f"translate({f(x)} {f(y)}) scale({f2(s)})")
def pebble(x,y,r,c,ln=INK): return oval(x,y,r,r*0.72,c,1,f'stroke="{ln}" stroke-width="{f2(r*0.16)}"')+oval(x-r*0.3,y-r*0.25,r*0.28,r*0.14,"#ffffff",0.5)
def obol(x,y,r,c=BRASS_L,ln=INK):
    """Small silver coin with Athena's owl and an olive sprig."""
    k=r/50; dk=mix(c,"#5a4a2a",0.38); return circle(x,y,r,c,1,f'stroke="{ln}" stroke-width="{f2(5*k)}"')+g(circle(0,0,42,"none",1,f'stroke="{dk}" stroke-width="2"')+path("M-4 -6C-22 0 -24 18 -16 26L-22 36L-10 31C2 32 12 22 12 6L10 -8Z",dk,ln,2.6)+path("M-12 4L-8 26M-5 2L-2 28M2 2L4 26",stroke=c,w=1.6,op=0.8)+path("M-8 30v8M0 30v8M-12 38h8M-4 38h8",stroke=ln,w=2.4)+path("M-15 -20C-15 -34 17 -34 17 -20C18 -8 10 -2 1 -2C-9 -2 -16 -8 -15 -20Z",dk,ln,2.6)+circle(-6,-18,7,c,1,f'stroke="{ln}" stroke-width="2.4"')+circle(9,-18,7,c,1,f'stroke="{ln}" stroke-width="2.4"')+circle(-6,-18,2.8,ln)+circle(9,-18,2.8,ln)+path("M1.5 -14L-1 -8H4Z",ln)+line("M-34 -14C-30 -26 -26 -30 -20 -34M-33 -18l-5 -5M-29 -26l-6 -3",2.6,ln),f"translate({f(x)} {f(y)}) scale({f2(k)})")
def crown_(T,x,y,s): return g(path("M-40 0L-46 -40L-24 -18L-12 -50L0 -20L12 -50L24 -18L46 -40L40 0Z",T.gold,T.l,4)+line("M-40 -8H40",3,T.l,0.7)+"".join(circle(q,-4,3.4,T.red) for q in(-24,0,24)),f"translate({f(x)} {f(y)}) scale({f2(s)})")
def fennel(T,x,y,s,ang=0): return g(path("M-7 0L-5 -170H5L7 0Z","#8d9a5a" if T.name=="colour" else T.d2,T.l,3)+line("M-7 -40H7M-6 -90H6M-6 -136H6",2.4,T.l)+"".join(line(f"M0 -36q{q} -14 {q*1.6} -40",2.6,"#8d9a5a" if T.name=="colour" else T.d2) for q in(-18,18))+glow(0,-180,54,"#ffb347",0.9)+path("M-8 -168C-16 -186 -4 -194 0 -212C8 -196 16 -186 8 -168Z","#f07c25" if T.name!="black" else T.red,"none",1)+path("M-4 -168C-8 -180 0 -186 1 -196C6 -186 8 -178 4 -168Z","#ffe08a"),f"translate({f(x)} {f(y)}) rotate({ang}) scale({f2(s)})")
def arrow_(T,x1,y1,x2,y2,w=5): a=math.degrees(math.atan2(y2-y1,x2-x1)); L=math.dist((x1,y1),(x2,y2)); return g(line(f"M0 0H{f(L-14)}",w,T.d if T.name!="red" else T.white)+path(f"M{f(L)} 0L{f(L-20)} -8V8Z",T.d if T.name!="red" else T.white,T.l,1)+"".join(line(f"M{q} 0l-14 -10M{q} 0l-14 10",w*0.6,T.red) for q in(4,14,24)),f"translate({f(x1)} {f(y1)}) rotate({f(a)})")
def bow(T,x,y,s): return path(f"M{f2(x-2*s)} {f2(y-26*s)}C{f2(x+6*s)} {f2(y-22*s)} {f2(x+10*s)} {f2(y-8*s)} {f2(x+4*s)} {f2(y)}C{f2(x+10*s)} {f2(y+8*s)} {f2(x+6*s)} {f2(y+22*s)} {f2(x-2*s)} {f2(y+26*s)}",stroke=T.l,w=3.2)+path(f"M{f2(x-2*s)} {f2(y-26*s)}C{f2(x+6*s)} {f2(y-22*s)} {f2(x+10*s)} {f2(y-8*s)} {f2(x+4*s)} {f2(y)}C{f2(x+10*s)} {f2(y+8*s)} {f2(x+6*s)} {f2(y+22*s)} {f2(x-2*s)} {f2(y+26*s)}",stroke=T.d2,w=1.9)
def bird(x,y,s,c,w=3): return line(f"M{f(x-16*s)} {f(y-6*s)}Q{f(x-6*s)} {f(y-10*s)} {f(x)} {f(y)}Q{f(x+6*s)} {f(y-10*s)} {f(x+16*s)} {f(y-6*s)}",w,c)
def fade(b,x0,y0,x1,y1,stops_=((0,1),(1,0)),box=(-3000,-3000,6000,6000)):
    """Dissolve a drawing along a line (in its own coordinates)."""
    m,u=uid(),uid(); X,Y,W,H=box; return f'<defs><linearGradient id="{u}" gradientUnits="userSpaceOnUse" x1="{f(x0)}" y1="{f(y0)}" x2="{f(x1)}" y2="{f(y1)}">'+"".join(f'<stop offset="{o}" stop-color="#ffffff" stop-opacity="{a}"/>' for o,a in stops_)+f'</linearGradient><mask id="{m}" maskUnits="userSpaceOnUse" x="{X}" y="{Y}" width="{W}" height="{H}"><rect x="{X}" y="{Y}" width="{W}" height="{H}" fill="url(#{u})"/></mask></defs><g mask="url(#{m})">{b}</g>'
def campfire(x,y,s): return glow(x,y-8*s,70*s,"#ffb04a",0.85)+path(f"M{f(x-9*s)} {f(y)}C{f(x-16*s)} {f(y-16*s)} {f(x-4*s)} {f(y-20*s)} {f(x)} {f(y-34*s)}C{f(x+6*s)} {f(y-20*s)} {f(x+16*s)} {f(y-14*s)} {f(x+9*s)} {f(y)}Z","#f07c25")+path(f"M{f(x-4*s)} {f(y)}C{f(x-7*s)} {f(y-9*s)} {f(x)} {f(y-12*s)} {f(x+s)} {f(y-19*s)}C{f(x+4*s)} {f(y-10*s)} {f(x+7*s)} {f(y-8*s)} {f(x+4*s)} {f(y)}Z","#ffe08a")
def thin(b,k): return re.sub(r'stroke-width="([\d.]+)"',lambda m: f'stroke-width="{f2(float(m[1])*k)}"',b)     # for a small drawing shown very large
def spindle(T): return thin(path("M0 -170V120",stroke=T.l,w=16)+path("M0 -170V120",stroke=T.d2,w=9)+path("M-58 40H58L40 66H-40Z",T.d if T.name!="colour" else CLAY,T.l,6)+path("M-8 -120C-46 -80 -48 0 -10 36H10C48 0 46 -80 8 -120Z",T.red,T.l,6)+"".join(line(f"M{-14-i*5} {-96+i*22}Q0 {-84+i*22} {14+i*5} {-100+i*22}",3,T.l,0.7) for i in range(6))+path("M0 -170C30 -200 10 -240 40 -290S30 -360 60 -400",stroke=T.l,w=9)+path("M0 -170C30 -200 10 -240 40 -290S30 -360 60 -400",stroke=T.red,w=5),1)
def kylix(T,x,y,s): return g(path("M-150 -60C-140 30 -70 62 -18 66V104H-60C-64 120 -40 128 0 128S64 120 60 104H18V66C70 62 140 30 150 -60Z",GLOSS,T.l,6)+path("M-146 -40C-220 -70 -226 0 -128 6M146 -40C220 -70 226 0 128 6",stroke=T.l,w=20)+path("M-146 -40C-220 -70 -226 0 -128 6M146 -40C220 -70 226 0 128 6",stroke=GLOSS,w=12)+"".join(path(sm([(q-44,-12),(q,-40),(q+44,-12),(q,10)]),"#f1e4cb",GLOSS,3)+circle(q,-14,15,GLOSS)+circle(q,-14,8,"#a13a22") for q in(-62,62))+line("M-140 -52H140",6,CLAYC)+f'<ellipse cx="0" cy="-60" rx="150" ry="20" fill="#3a2419" stroke="{T.l}" stroke-width="6"/>',f"translate({x} {y}) scale({s})")
