"""Original Christmas artwork: elements, scenes, greeting cards, patterns and animated loops.
usage: xmas_kit.py fontcache    -> assets/christmas_kit/{elements,scenes,cards,patterns,loops}/*.svg + kit.json
Then: node tools/xmas_render.js   (WebP exports). Fonts (SIL OFL) are converted to outlines, so SVGs need none."""
import sys, os, re, json, math, random, shutil, collections, requests
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from xmas_art import *
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
ROOT="/home/user/material_library"; OUT=ROOT+"/assets/christmas_kit"; FC=sys.argv[1]; os.makedirs(FC,exist_ok=True)
FAM={"script":"Great+Vibes","serif":"Playfair+Display:wght@700","caps":"Cormorant+Garamond:wght@600"}; _F={}
def font(k):
    if k not in _F:
        p=f"{FC}/{k}.ttf"
        if not os.path.exists(p):
            css=requests.get("https://fonts.googleapis.com/css2?family="+FAM[k],timeout=60).text
            open(p,"wb").write(requests.get(re.search(r"url\((https://[^)]+\.ttf)\)",css).group(1),timeout=60).content)
        _F[k]=TTFont(p)
    return _F[k]
def text(s,k,size,cx,y,fill,track=0.0,maxw=None,extra=""):
    F=font(k); gs=F.getGlyphSet(); cmap=F.getBestCmap(); upm=F["head"].unitsPerEm
    names=[cmap.get(ord(c),".notdef") for c in s]; width=sum(gs[n].width+track*upm for n in names)-track*upm
    sc=size/upm
    if maxw and width*sc>maxw: sc=maxw/width
    out=""; x=0
    for n in names:
        pen=SVGPathPen(gs); gs[n].draw(pen); d=pen.getCommands()
        if d: out+=f'<path transform="translate({x:.0f} 0)" d="{d}"/>'
        x+=gs[n].width+track*upm
    return f'<g transform="translate({f(cx-width*sc/2)} {f(y)}) scale({sc:.5f} {-sc:.5f})" fill="{fill}" {extra}>{out}</g>'
def svg(w,h,body): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{body}</svg>'
# =============== ELEMENTS (1000x1000, transparent) ===============
def E_bauble(col,deco,seed): return lambda: bauble(500,560,330,col,deco,string=190,seed=seed)
def E_tree_classic(): return tree_decorated(500,120,930,350,7,0.05)
def E_tree_snowy():
    return (f'<ellipse cx="500" cy="925" rx="330" ry="38" fill="#e8f0ff"/>'+pine(500,70,925,330,11,0.55,["#0c2f33","#134046","#1d5558","#2a6a68","#41837c"]))
def E_tree_gold():
    gold,d=lin([(0,"#fff6c8",1),(0.5,"#e8bd55",1),(1,"#a9751a",1)],0,0,0,1,'gradientUnits="userSpaceOnUse"'); d=d.replace('y2="1"','y2="1000"')
    P=[]; turns=8.5
    for i in range(700):
        t=i/699; a=t*turns*TAU; w=14+330*t; P.append((500+w*math.sin(a),150+700*t+w*0.17*math.cos(a)))
    front="".join(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}" for i,((x0,y0),(x1,y1)) in enumerate(zip(P,P[1:])) if math.cos(i/699*turns*TAU)>=0)
    back="".join(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}" for i,((x0,y0),(x1,y1)) in enumerate(zip(P,P[1:])) if math.cos(i/699*turns*TAU)<0)
    rnd=random.Random(5); out=d+path(back,stroke=gold,w=4,op=0.4)+path(front,stroke=gold,w=9)
    for i in range(20,700,21):
        x,y=P[i]; out+=glow(x,y,26,"#ffe08a",0.8)+(circle(x,y,7,"#fff7d6") if i%2 else star(x,y,13,"#fff7d6",4,0.28))
    return out+glow(500,120,120,"#ffe08a",0.9)+star(500,120,56,gold,5,0.44)+path("M500 860V935M450 935H550",stroke=gold,w=10)
def E_tree_paper():
    out=f'<ellipse cx="500" cy="905" rx="250" ry="24" fill="#000000" opacity="0.18"/>'+rect(470,820,60,85,"#6b4226",6)
    cols=["#0f5c43","#14704f","#1a845b","#2b9a68","#45b078"]
    for i,(y,w) in enumerate(((820,330),(700,285),(580,240),(465,190),(360,140))):
        top=y-230+i*12; d=f"M500 {f(top)}L{f(500+w)} {y}"+"".join(f"Q{f(500+w-(k+0.5)*w/3)} {y+38} {f(500+w-(k+1)*w/3)} {y}" for k in range(6))+"Z"
        out+=path(d,"#000000",op=0.22,extra='transform="translate(0 16)"')+path(d,cols[i])
    rnd=random.Random(3)
    for i in range(26):
        t=rnd.random(); y=250+540*t; x=500+rnd.uniform(-1,1)*(40+240*t); out+=circle(x,y,rnd.uniform(9,17),rnd.choice(["#f6e7b4","#d93a4a","#f2b13c","#fbf6ea"]))
    return out+star(500,135,66,"#f2b13c")
def E_wreath(style,seed,snow=0.0): return lambda: wreath(500,470,300,seed,style,snow)
def E_flake(seed,col): return lambda: glow(500,500,470,"#bfe0ff",0.3)+snowflake(500,500,420,seed,col,1,15)
def E_poinsettia(col,seed): return lambda: poinsettia(500,500,400,seed,col)
def E_holly(): return holly_sprig(500,500,380,0)
def E_mistletoe(): return mistletoe(500,40,900,4)
def E_pine_branch():
    rnd=random.Random(8); spines=[]; main=[(60,430),(330,470),(600,500),(930,470)]; spines.append(main)
    for i in range(16):
        x=110+i*48; y=440+60*math.sin(math.pi*(x-60)/870); s=(-1,1)[i%2]; L=rnd.uniform(150,260)*(1-abs(i-7)/22)
        spines.append([(x,y),(x+L*0.55,y+s*L*0.45),(x+L,y+s*L*0.55)])
    return path("M60 430C300 470 620 520 930 470",stroke="#5a3a20",w=15)+needles(spines,rnd,44,5,GREENS,0.05,7)+pinecone(430,590,200,8)+pinecone(560,605,170,-18)+"".join(berry(x,y,24) for x,y in ((500,500),(535,478),(478,465)))+bow(505,470,95)
def E_gifts():
    return gift(120,500,330,330,"#b3122c","#e8c35a","dots")+gift(560,600,300,230,"#0f5c43","#f4ead2","stripes")+gift(360,660,270,200,"#1b3f86","#e2e8f5","flakes")
def E_gift(p,r,pt): return lambda: gift(200,300,600,560,p,r,pt)
def E_candles():
    rnd=random.Random(2); base=[[(500+r*math.cos(a),800+r*0.22*math.sin(a)),(500+(r+90)*math.cos(a+0.35),800+(r+90)*0.22*math.sin(a+0.35))] for r,a in [(rnd.uniform(150,300),TAU*i/60) for i in range(60)]]
    return candle(340,800,330,110,"#b3122c")+candle(520,810,470,130)+candle(700,800,260,110,"#1c6b48")+needles(base,rnd,40,5,GREENS,0.04,7)+"".join(berry(x,y,22) for x,y in ((420,830),(445,850),(610,845),(280,800),(720,815)))+pinecone(590,850,120,78)+pinecone(400,860,110,-70)
def E_bells():
    return path("M500 250C440 330 390 360 345 400M500 250C560 330 610 360 655 400",stroke="#c4122f",w=16)+bell(345,610,440,14)+bell(655,610,440,-14)+holly_sprig(500,250,190,90)+bow(500,210,130)
def E_stockings():
    return path("M60 190Q500 260 940 190",stroke="#e8c35a",w=10)+stocking(230,500,480,"#b3122c","flake",6)+stocking(540,540,480,"#0f5c43","trees",0)+stocking(790,500,420,"#1b3f86","bands",-6)
def E_candycanes(): return candy_cane(420,520,760,-22)+g(candy_cane(0,0,760,-22),"translate(580 520) scale(-1 1)")+bow(500,640,190,"#0f5c43")
def E_snowman(): return snowman(500,930,780)
def E_gingerbread(): return gingerbread(500,520,900)
def E_reindeer(): return glow(500,520,460,"#ffe2a6",0.22)+reindeer_head(500,560,950)+bow(500,895,90)
def E_lantern(): return lantern(500,110,820)+needles([[(160,930),(420,900),(640,930),(860,905)]],random.Random(4),60,6,GREENS,0.08,8)+"".join(berry(x,y,24) for x,y in ((290,900),(320,925),(690,905)))
def house_cluster(x,base,k,seed):
    out=""; rnd=random.Random(seed)
    for i,(dx,w,h,wall,roof) in enumerate(((0,150,120,"#8c3b33","#2b3054"),(165,120,175,"#2f5a63","#3a2746"),(300,175,130,"#a8772f","#38304f"),(490,115,105,"#59447a","#26314f"))):
        out+=house(x+dx*k,base+rnd.uniform(-6,8)*k,w*k,h*k,wall,roof,seed+i)
    return out
def E_cottage(): return f'<ellipse cx="500" cy="860" rx="440" ry="60" fill="#e8f0ff"/>'+fir_flat(160,850,430,"#14464a","#eef5ff")+fir_flat(855,860,520,"#0f3a40","#eef5ff")+house(280,855,440,360,"#8c3b33","#2b3054",3)
def globe_body(cx,cy,r):
    c=uid(); out=f'<defs><clipPath id="{c}"><circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}"/></clipPath></defs>'
    u,d=rad([(0,"#3f78c9",1),(0.7,"#173a78",1),(1,"#0a1c42",1)],0.45,0.4,0.65); out+=d+circle(cx,cy,r,u)
    inner=snowfall(int(r*2),int(r*1.5),110,6,r*0.012)
    out+=f'<g clip-path="url(#{c})">'+g(inner,f"translate({f(cx-r)} {f(cy-r)})")+fir_flat(cx-r*0.56,cy+r*0.55,r*0.9,"#10414a","#e8f2ff")+fir_flat(cx+r*0.6,cy+r*0.55,r*0.76,"#14525a","#e8f2ff")
    out+=house(cx-r*0.32,cy+r*0.56,r*0.6,r*0.45,"#8c3b33","#2b3054",9)+f'<ellipse cx="{f(cx)}" cy="{f(cy+r*0.9)}" rx="{f(r*1.2)}" ry="{f(r*0.42)}" fill="#eef4ff"/></g>'
    u,d=rad([(0,"#ffffff",0),(0.78,"#ffffff",0),(1,"#dcefff",0.55)]); out+=d+circle(cx,cy,r,u)
    out+=path(f"M{f(cx-r*0.8)} {f(cy+r*0.15)}A{f(r*0.82)} {f(r*0.82)} 0 0 1 {f(cx-r*0.12)} {f(cy-r*0.82)}",stroke="#ffffff",w=r*0.05,op=0.6)+circle(cx-r*0.66,cy+r*0.38,r*0.03,"#ffffff",0.6)
    gold,d=lin([(0,"#5c3a06",1),(0.4,"#f6d775",1),(1,"#6b470c",1)],0,0,1,0)
    wood,d2=lin([(0,"#3a1c10",1),(0.45,"#8a4a28",1),(1,"#2c140a",1)],0,0,1,0)
    out+=d+d2+path(f"M{f(cx-r*0.72)} {f(cy+r*0.82)}Q{f(cx)} {f(cy+r*1.02)} {f(cx+r*0.72)} {f(cy+r*0.82)}L{f(cx+r*0.86)} {f(cy+r*1.3)}Q{f(cx)} {f(cy+r*1.52)} {f(cx-r*0.86)} {f(cy+r*1.3)}Z",wood)
    return out+path(f"M{f(cx-r*0.72)} {f(cy+r*0.82)}Q{f(cx)} {f(cy+r*1.02)} {f(cx+r*0.72)} {f(cy+r*0.82)}",stroke=gold,w=r*0.07)+path(f"M{f(cx-r*0.83)} {f(cy+r*1.24)}Q{f(cx)} {f(cy+r*1.46)} {f(cx+r*0.83)} {f(cy+r*1.24)}",stroke=gold,w=r*0.035)
def E_snowglobe(): return globe_body(500,420,330)
def E_star():
    gold,d=lin([(0,"#fff9dc",1),(0.45,"#f2c85a",1),(1,"#a06a10",1)],0,0,1,1); out=d+glow(500,500,480,"#ffd76a",0.6)
    out+="".join(path(f"M500 500L{f(500+(430 if i%2==0 else 300)*math.sin(TAU*i/16))} {f(500-(430 if i%2==0 else 300)*math.cos(TAU*i/16))}",stroke="#ffe9a8",w=3,op=0.65) for i in range(16))
    out+=star(500,500,300,gold,5,0.45)
    for i in range(5):
        a=TAU*i/5; out+=poly([(500,500),(500+300*math.sin(a),500-300*math.cos(a)),(500+135*math.sin(a+TAU/10),500-135*math.cos(a+TAU/10))],"#ffffff",0.32)
    return out+star(500,500,90,"#fffbe8",5,0.45,0.9)
def garland_body(w,y,sag,n,seed,lights=True,scale=1.0):
    rnd=random.Random(seed); spans=max(1,round(w/(520*scale))); spine=[]
    for i in range(spans*24+1):
        x=w*i/(spans*24); t=(i%24)/24; spine.append((x,y+sag*4*t*(1-t)+rnd.uniform(-5,5)))
    out=needles([spine],rnd,58*scale,5*scale,GREENS,0.04,3.4*scale)
    cols=["ruby","gold","emerald","sapphire","ruby","gold"]
    for k in range(n):
        i=int((k+0.5)*len(spine)/n); x,yy=spine[i]
        if k%2==0: out+=bauble(x,yy+58*scale,34*scale,cols[(k//2)%6],["plain","bands","flake","zigzag"][(k//2)%4],string=14*scale,seed=k)
        else: out+=holly_sprig(x,yy,62*scale,rnd.uniform(-30,30))
    if lights:
        for i in range(3,len(spine),5):
            x,yy=spine[i]; c=rnd.choice(["#ffd36b","#fff0c0","#ff9a5c"]); out+=glow(x,yy+rnd.uniform(-22,26)*scale,30*scale,c,0.95)+circle(x,yy,5*scale,"#fffbe8")
    for i in range(spans+1): out+=bow(w*i/spans,y,62*scale)
    return out
def E_garland(): return garland_body(1000,330,190,7,3,True,1.15)
ELEMENTS=[("bauble-ruby-flake","Ruby glass bauble with a snowflake",E_bauble("ruby","flake",1)),("bauble-gold-filigree","Gold bauble with filigree",E_bauble("gold","filigree",2)),
 ("bauble-emerald-bands","Emerald bauble with gold bands",E_bauble("emerald","bands",3)),("bauble-sapphire-stars","Sapphire bauble with gold stars",E_bauble("sapphire","stars",4)),
 ("bauble-pearl-zigzag","Pearl bauble with zigzag trim",E_bauble("pearl","zigzag",5)),("bauble-plum-plain","Plum gloss bauble",E_bauble("plum","plain",6)),
 ("tree-decorated","Needle-drawn fir with baubles, beads and lights",E_tree_classic),("tree-snowy-pine","Snow-laden pine",E_tree_snowy),("tree-gold-spiral","Gold light-spiral tree",E_tree_gold),("tree-paper-cut","Layered paper-cut tree",E_tree_paper),
 ("wreath-classic","Fir wreath with holly, cones and a red bow",E_wreath("classic",1)),("wreath-frost","Frosted wreath with pearl baubles and a blue bow",E_wreath("frost",2,0.35)),("wreath-golden","Golden-green wreath",E_wreath("golden",3)),
 ("poinsettia-red","Red poinsettia bloom",E_poinsettia("#cc1832",1)),("poinsettia-ivory","Ivory poinsettia bloom",E_poinsettia("#e9ddc0",5)),
 ("holly-sprig","Holly leaves and berries",E_holly),("mistletoe","Hanging mistletoe with ribbon",E_mistletoe),("pine-branch","Fir branch with cones and berries",E_pine_branch),
 *[(f"snowflake-{i+1}",f"Six-fold snowflake, design {i+1}",E_flake(s,c)) for i,(s,c) in enumerate(((2,"#eaf6ff"),(5,"#cfe8ff"),(8,"#ffffff"),(13,"#bfe3ff"),(21,"#e8f2ff"),(34,"#ffe7ad")))],
 ("gift-stack","Three wrapped gifts",E_gifts),("gift-red","Red gift with gold bow",E_gift("#b3122c","#e8c35a","dots")),("gift-green","Green gift with ivory bow",E_gift("#0f5c43","#f4ead2","stripes")),("gift-blue","Blue gift with silver bow",E_gift("#1b3f86","#dfe6f4","flakes")),
 ("candles","Three candles in greenery",E_candles),("bells","Pair of gold bells with holly",E_bells),("stockings","Three stockings on a cord",E_stockings),("candy-canes","Crossed candy canes",E_candycanes),
 ("lantern","Candle lantern in snowy greenery",E_lantern),("snowman","Snowman with hat and scarf",E_snowman),("gingerbread","Iced gingerbread figure",E_gingerbread),("reindeer","Reindeer head with holly",E_reindeer),
 ("cottage","Lit cottage between snowy firs",E_cottage),("snow-globe","Snow globe with a village",E_snowglobe),("star-of-light","Radiant gold star",E_star),("garland","Fir garland with baubles and lights",E_garland)]
# =============== SCENES (art to the right on desktop, top on mobile) ===============
def moon(x,y,r): return glow(x,y,r*4,"#fff1c4",0.45)+circle(x,y,r,"#fff6d8")+circle(x-r*0.3,y-r*0.15,r*0.17,"#efe2b8")+circle(x+r*0.25,y+r*0.3,r*0.12,"#efe2b8")+circle(x+r*0.15,y-r*0.4,r*0.08,"#efe2b8")
def S_village(W,H,wide,snow=True):
    out=sky(W,H,["#070d2b","#17245a","#3b4a86","#8a6f9a"])+stars_field(W,int(H*0.6),240,4)+moon(W*(0.82 if wide else 0.76),H*(0.19 if wide else 0.11),70)
    y=H*(0.66 if wide else 0.44); h1,P=hill(W,H,y,40,2,"#8b98c8","#4b5a8f"); out+=h1+forest(P,W,90 if wide else 50,1,60,130,"#27376a")
    h2,P=hill(W,H,y+120,36,5,"#c9d4f2","#7d8fc4"); out+=h2+forest(P,W,34 if wide else 20,2,120,230,"#14424c","#dfe9ff",keep=(lambda x:x<W*0.46 or x>W*0.93) if wide else (lambda x:x<W*0.12 or x>W*0.84))
    cx=W*0.5 if wide else W*0.16; k=1.3 if wide else 1.0; by=hill_y(P,cx+300*k)+40
    out+=house_cluster(cx,by,k,7)
    h3,P=hill(W,H,by+95 if wide else by+120,34,9,"#eef4ff","#aebbe0"); out+=h3+forest(P,W,10,3,200,330,"#0b2f38","#eef5ff",30,keep=lambda x:x<W*0.14 or x>W*0.9)
    return out+(snowfall(W,H,520,11,6) if snow else "")
def S_papercut(W,H,wide,pal=("#dceaf4","#b4d2e4","#84b0cf","#4f87ae","#2c5f87","#153a5c","#0b2440")):
    out=sky(W,H,[pal[0],"#f6efe4"])+circle(W*(0.74 if wide else 0.62),H*(0.3 if wide else 0.2),150,"#fdf3d6")
    base=H*(0.5 if wide else 0.34); step=H*(0.09 if wide else 0.06)
    for i,col in enumerate(pal[1:]):
        hl,P=hill(W,H,base+i*step,34,i*3+1,col,col)
        out+=hl.replace('<path ','<path transform="translate(0 -14)" opacity="0.2" ',1) if False else ""
        sh,_=hill(W,H,base+i*step-12,34,i*3+1,"#0b2440","#0b2440"); out+=f'<g opacity="0.16">{sh}</g>'+hl
        out+=forest(P,W,int((14 if wide else 8)+i*1),20+i,60+i*22,130+i*44,col,"#f4f8ff" if i<2 else "",8,keep=(lambda x:x>W*0.4 or i<3) if wide else None)
    return out+snowfall(W,H,260,3,7)
def S_aurora(W,H,wide):
    out=sky(W,H,["#030a1f","#082044","#0d3552"])+stars_field(W,int(H*0.75),320,9)
    for k,(col,y0,amp,sh) in enumerate((("#3df2b0",0.24,70,0.3),("#4ad0ff",0.34,90,0.22),("#a879ff",0.17,55,0.2))):
        rnd=random.Random(40+k); u,d=lin([(0,col,0),(0.75,col,sh),(1,col,0)]); n=110
        b=uid(); out+=d+f'<defs><filter id="{b}" x="-10%" y="-30%" width="120%" height="160%"><feGaussianBlur stdDeviation="16 7"/></filter></defs>'+g("".join(rect(W*i/n,H*y0+amp*math.sin(i/n*TAU*1.3+k*2)+rnd.uniform(-10,10)-H*0.2,W/n*2.4,H*0.2*rnd.uniform(0.85,1.2),u,W/n*1.2) for i in range(n)),"",f'filter="url(#{b})"')
    y=H*(0.72 if wide else 0.5); h1,P=hill(W,H,y,60,3,"#173a5e","#0d2440"); out+=h1+forest(P,W,110 if wide else 70,5,70,170,"#07182c")
    h2,P=hill(W,H,y+130,40,8,"#cfe4ff","#6d8fc0"); out+=h2
    cx=W*(0.73 if wide else 0.5); base=hill_y(P,cx)+60
    out+=glow(cx,base-260,420,"#ffd98a",0.3)+tree_decorated(cx,base-(640 if wide else 700),base,240 if wide else 290,17,0.12)
    out+=gift(cx-240,base-90,110,90,"#b3122c")+gift(cx+120,base-70,130,70,"#0f5c43","#f4ead2","stripes")
    return out+forest(P,W,14,12,120,260,"#0a2438","#e6f1ff",40,keep=lambda x:(x<W*0.33 or x>W*0.93) if wide else (x<W*0.14 or x>W*0.86))+snowfall(W,H,330,5,5)
def S_deco(W,H,wide,bg=("#062a22","#0c4636")):
    u,d=rad([(0,bg[1],1),(1,bg[0],1)],0.72 if wide else 0.5,0.45 if wide else 0.3,0.8); out=d+rect(0,0,W,H,u)
    cx=W*0.72 if wide else W*0.5; cy=H*0.5 if wide else H*0.31
    out+="".join(path(f"M{f(cx)} {f(cy-330)}L{f(cx+1500*math.sin(TAU*i/36))} {f(cy-330-1500*math.cos(TAU*i/36))}",stroke="#e8bd55",w=2,op=0.16) for i in range(36))
    s=0.98 if wide else 1.05; out+=g(E_tree_gold(),f"translate({f(cx-500*s)} {f(cy-520*s)}) scale({s})")
    gold,d=lin([(0,"#fff2b8",1),(1,"#b27e1c",1)]); out+=d
    for m,sw in ((36,3),(52,1.2)): out+=f'<rect x="{m}" y="{m}" width="{W-2*m}" height="{H-2*m}" fill="none" stroke="{gold}" stroke-width="{sw}"/>'
    for x,y,a in ((52,52,0),(W-52,52,90),(W-52,H-52,180),(52,H-52,270)): out+=g("".join(path(f"M{r} 0A{r} {r} 0 0 1 0 {r}",stroke=gold,w=2) for r in (30,55,80)),f"translate({x} {y}) rotate({a})")
    rnd=random.Random(6); return out+"".join(star(rnd.uniform(80,W-80),rnd.uniform(80,H-80),rnd.uniform(5,14),"#f6d775",4,0.2,rnd.uniform(0.4,0.9)) for _ in range(90))
def bokeh(W,H,seed,cols,n=110):
    rnd=random.Random(seed); out=""
    for _ in range(n):
        x,y,r=rnd.uniform(0,W),rnd.uniform(0,H),rnd.uniform(14,80); c=rnd.choice(cols); u,d=rad([(0,c,0.5),(0.75,c,0.32),(1,c,0)]); out+=d+circle(x,y,r,u,round(rnd.uniform(0.25,0.8),2))
    return out
def S_hanging(W,H,wide,bg=("#2a0410","#7c0d25"),cols=("ruby","gold","ruby","pearl","gold","ruby","emerald")):
    u,d=rad([(0,bg[1],1),(1,bg[0],1)],0.68 if wide else 0.5,0.4 if wide else 0.3,0.85); out=d+rect(0,0,W,H,u)+bokeh(W,H,8,["#ffcf6b","#ff8c6b","#ffe9b0"])
    rnd=random.Random(12)
    spots=[(1000,330,88),(1150,560,130),(1330,270,70),(1450,470,165),(1650,330,100),(1780,620,82),(1600,720,56)] if wide else [(170,420,110),(360,760,140),(540,330,80),(690,620,185),(890,400,115),(930,900,75),(170,950,70)]
    for i,(x,y,r) in enumerate(spots): out+=bauble(x,y,r,cols[i%len(cols)],["flake","filigree","bands","plain","stars","zigzag","bands"][i],string=y,seed=i)
    top=needles([[(W*(0.42 if wide else 0)+i*60,rnd.uniform(-10,46)) for i in range(int(W*(0.6 if wide else 1.05)/60)+1)]],rnd,95,6,GREENS,0.05,3.6)
    out+=top+"".join(star(rnd.uniform(W*0.45 if wide else 0,W),rnd.uniform(90,H*0.9 if wide else H*0.55),rnd.uniform(6,18),"#ffe9ac",4,0.16,0.85) for _ in range(34))
    return out
def S_botanical(W,H,wide,paper=("#f7f0e2","#efe4cf")):
    out=sky(W,H,list(paper))+"".join(circle(x,y,1.3,"#b7a47f",0.35) for rnd in [random.Random(1)] for x,y in [(rnd.uniform(0,W),rnd.uniform(0,H)) for _ in range(1600)])
    def corner(cx,cy,rot,sc,seed):
        rnd=random.Random(seed); spines=[]
        for a,L in ((8,520),(32,430),(58,470),(82,390)):
            a=math.radians(a); p=[(0,0)]
            for k in (0.35,0.7,1.0): p.append((L*k*math.cos(a)+rnd.uniform(-20,20),L*k*math.sin(a)+rnd.uniform(-20,20)))
            spines.append(p)
            for k in (0.3,0.5,0.7):
                for s in (-0.6,0.6): spines.append([(L*k*math.cos(a),L*k*math.sin(a)),(L*k*math.cos(a)+L*0.24*math.cos(a+s),L*k*math.sin(a)+L*0.24*math.sin(a+s))])
        body="".join(path("M"+" L".join(f"{f(x)} {f(y)}" for x,y in s),stroke="#6a4a2a",w=4) for s in spines[::7])+needles(spines,rnd,36,3.4,GREENS,0,4.2)
        body+=poinsettia(130,130,125,seed)+holly_sprig(285,95,105,20)+holly_sprig(90,300,95,100)+pinecone(250,215,130,-45)+pinecone(330,170,100,-70)
        body+="".join(berry(rnd.uniform(60,400),rnd.uniform(60,330),12) for _ in range(12))
        return g(body,f"translate({f(cx)} {f(cy)}) rotate({rot}) scale({sc})")
    k=1.15 if wide else 1.05
    out+=corner(W,0,90,k,3)+corner(W,H,180,k,5)
    if not wide: out+=corner(0,0,0,0.9,7)
    else: out+=g(corner(0,0,0,0.5,9),f"translate(0 0)")
    cx=W*0.73 if wide else W*0.5; cy=H*0.5 if wide else H*0.36
    out+=circle(cx,cy,250,"none",1,'stroke="#b8903a" stroke-width="2.5"')+circle(cx,cy,236,"none",1,'stroke="#b8903a" stroke-width="1"')
    return out+text("Joy","script",230,cx,cy+50,"#8d1027",maxw=360)+text("TO THE WORLD","caps",34,cx,cy+166,"#1d5a3c",0.22)
def S_window(W,H,wide):
    out=sky(W,H,["#3a1710","#22100c"])
    out+="".join(path(f"M{x} 0V{H}",stroke="#5a2a1c",w=3,op=0.4) for x in range(0,W,74))
    wx,wy,ww,wh=(W*0.52,H*0.09,W*0.4,H*0.68) if wide else (W*0.1,H*0.07,W*0.8,H*0.45)
    c=uid(); d=f"M{f(wx)} {f(wy+wh)}V{f(wy+ww*0.3)}Q{f(wx)} {f(wy)} {f(wx+ww/2)} {f(wy)}Q{f(wx+ww)} {f(wy)} {f(wx+ww)} {f(wy+ww*0.3)}V{f(wy+wh)}Z"
    out+=glow(wx+ww/2,wy+wh/2,ww*0.95,"#ffb257",0.28)+f'<defs><clipPath id="{c}"><path d="{d}"/></clipPath></defs>'
    scene=sky(int(ww),int(wh),["#0a1440","#2a3b78","#6d6a9e"])+stars_field(int(ww),int(wh*0.6),90,3)+moon(ww*0.76,wh*0.2,38)
    h1,P=hill(int(ww),int(wh),wh*0.66,20,4,"#aebbe4","#6d80b8"); scene+=h1+forest(P,int(ww),22,6,60,150,"#163e52","#dfe9ff")
    h2,P=hill(int(ww),int(wh),wh*0.82,14,6,"#f0f5ff","#b9c6e8"); scene+=h2+house(ww*0.16,hill_y(P,ww*0.25)+14,ww*0.2,ww*0.15,seed=4)+house(ww*0.6,hill_y(P,ww*0.7)+18,ww*0.16,ww*0.13,"#2f5a63","#3a2746",5)+snowfall(int(ww),int(wh),150,8,4.5)
    out+=f'<g clip-path="url(#{c})">{g(scene,f"translate({f(wx)} {f(wy)})")}</g>'
    wood="#8a4b2a"; out+=path(d,stroke=wood,w=30)+path(d,stroke="#c07a45",w=6)+path(f"M{f(wx+ww/2)} {f(wy)}V{f(wy+wh)}M{f(wx)} {f(wy+wh*0.52)}H{f(wx+ww)}",stroke=wood,w=15)
    out+=rect(wx-50,wy+wh,ww+100,38,"#a8633a",8)+rect(wx-50,wy+wh,ww+100,9,"#d89a63",4)
    out+=g(wreath(0,0,78,4),f"translate({f(wx+ww/2)} {f(wy+wh*0.27)})")+path(f"M{f(wx+ww/2)} {f(wy)}v{f(wh*0.27-82)}",stroke="#c4122f",w=7)
    s=wy+wh; rnd=random.Random(9)
    out+=candle(wx+ww*0.11,s,150,46,"#b3122c")+candle(wx+ww*0.2,s,100,40)+candle(wx+ww*0.87,s,130,44)+gift(wx+ww*0.66,s-66,88,66,"#0f5c43","#f4ead2","stripes")
    out+=needles([[(wx-40+i*(ww+80)/14,s+4+rnd.uniform(-6,10)) for i in range(15)]],rnd,34,3.6,GREENS,0.03,4)+"".join(berry(wx+ww*t,s+rnd.uniform(0,16),10) for t in (0.05,0.3,0.33,0.55,0.58,0.8,0.97))
    gy=H*(0.9 if wide else 0.7)
    return out+g("".join(stocking(0,0,200,c_,m,a) for c_,m,a in [("#b3122c","flake",4)]),f"translate({f(wx+ww*0.22)} {f(gy)})")+g(stocking(0,0,200,"#0f5c43","trees",-2),f"translate({f(wx+ww*0.5)} {f(gy)})")+g(stocking(0,0,200,"#e9ddc0","bands",-5),f"translate({f(wx+ww*0.78)} {f(gy)})") if wide else out+g(stocking(0,0,230,"#b3122c","flake",4),f"translate({f(W*0.3)} {f(s+150)})")+g(stocking(0,0,230,"#0f5c43","trees",-4),f"translate({f(W*0.7)} {f(s+150)})")
def S_globe(W,H,wide):
    u,d=rad([(0,"#24386e",1),(1,"#070b22",1)],0.72 if wide else 0.5,0.45 if wide else 0.32,0.75); out=d+rect(0,0,W,H,u)+bokeh(W,H,15,["#ffcf6b","#8fc6ff","#ffffff"],90)
    cx=W*0.72 if wide else W*0.5; cy=H*0.43 if wide else H*0.3; r=330 if wide else 370
    out+=glow(cx,cy,r*1.7,"#8fc6ff",0.28)+globe_body(cx,cy,r)
    return out+pine(cx-r*1.15,cy+r*0.55,cy+r*1.55,r*0.32,5,0.3,trunk=False)+bauble(cx+r*1.08,cy+r*1.28,r*0.2,"gold","bands")+bauble(cx+r*0.8,cy+r*1.4,r*0.13,"ruby","flake")+snowfall(W,H,200,21,5)
def S_wreath(W,H,wide,style="classic",bg=("#123b33","#05140f"),seed=1):
    u,d=rad([(0,bg[0],1),(1,bg[1],1)],0.72 if wide else 0.5,0.48 if wide else 0.32,0.75); out=d+rect(0,0,W,H,u)+bokeh(W,H,seed+2,["#ffd98a","#fff2c8"],60)
    cx=W*0.72 if wide else W*0.5; cy=H*0.46 if wide else H*0.31; R=300 if wide else 330
    out+=glow(cx,cy,R*1.6,"#ffd98a",0.22)+wreath(cx,cy,R,seed,style,0.3 if style=="frost" else 0.0)
    return out+text("Merry","script",R*0.42,cx,cy-R*0.03,"#fdf3d9")+text("Christmas","script",R*0.42,cx,cy+R*0.34,"#fdf3d9",maxw=R*1.3)+snowfall(W,H,140,seed,4)
def S_nordic(W,H,wide,pal=("#f5ecdd","#b3122c","#14533d","#d9a73c")):
    bg,red,grn,gold=pal; out=rect(0,0,W,H,bg)
    def band(y):
        o=rect(0,y,W,70,red)
        for i in range(W//46+1):
            x=i*46+23; o+=poly([(x,y+12),(x+15,y+35),(x,y+58),(x-15,y+35)],bg)+circle(x+23,y+35,5,bg)
        return o
    out+=band(0)+band(H-70)
    cx=W*0.72 if wide else W*0.5; top=150 if wide else 180; u=30 if wide else 34
    for row in range(18):
        half=1+row%6+row//6*2
        for i in range(-half,half+1): 
            x,y=cx+i*u,top+row*u; out+=poly([(x,y-u*0.62),(x+u*0.55,y),(x,y+u*0.62),(x-u*0.55,y)],grn if (i+row)%5 else gold)
    out+=rect(cx-u,top+18*u-8,2*u,u*2,"#6b4226")+star(cx,top-u*1.7,u*1.7,gold,8,0.45)
    for s in (-1,1):
        x=cx+s*u*11.5 if wide else cx+s*u*11
        for k,y in enumerate(range(top+40,top+18*u,110)):
            out+=g(snowflake(0,0,30,k+3,red if k%2 else grn),f"translate({f(x)} {f(y)})")
        out+=gift(cx+s*u*5-45,top+18*u+u*2-92,90,82,red if s<0 else grn,gold,"dots")
    return out
SCENES=[("midnight-village","Moonlit village in snow",S_village),("paper-forest","Layered paper-cut snow forest",S_papercut),("aurora-tree","Decorated tree under northern lights",S_aurora),
 ("gold-deco","Gold art-deco light tree on deep green",S_deco),("hanging-baubles","Glass baubles on crimson with bokeh",S_hanging),("botanical-joy","Botanical ivory frame with 'Joy to the World'",S_botanical),
 ("window-eve","Firelit window looking onto a snowy night",S_window),("snow-globe","Snow globe in blue lamplight",S_globe),("wreath-merry","Fir wreath with 'Merry Christmas'",S_wreath),("nordic-knit","Nordic knitted-pattern tree",S_nordic),
 ("sapphire-baubles","Silver and sapphire baubles",lambda W,H,wide:S_hanging(W,H,wide,("#050a24","#173a78"),("sapphire","pearl","sapphire","plum","pearl","sapphire","gold"))),
 ("frost-wreath","Frosted wreath in winter blue",lambda W,H,wide:S_wreath(W,H,wide,"frost",("#2a5578","#081a30"),2)),
 ("dusk-papercut","Paper-cut forest at rose dusk",lambda W,H,wide:S_papercut(W,H,wide,("#f7d3c6","#e9a9a6","#c87f94","#9a5c84","#6c4374","#43305f","#261f45")))]
# =============== CARDS (1500x2100) ===============
def card(art,big,small,fill,sub_fill,frame="#d9b25a",big_font="script",size=250,y=1640):
    def make():
        out=art()
        out+=f'<rect x="55" y="55" width="1390" height="1990" rx="18" fill="none" stroke="{frame}" stroke-width="5"/><rect x="78" y="78" width="1344" height="1944" rx="10" fill="none" stroke="{frame}" stroke-width="1.5"/>'
        sh='opacity="0.35"'
        for i,line_ in enumerate(big):
            yy=y+i*size*0.86
            out+=text(line_,big_font,size,754,yy+6,"#000000",maxw=1180,extra=sh)+text(line_,big_font,size,750,yy,fill,maxw=1180)
        return out+text(small,"caps",54,750,y+(len(big)-1)*size*0.86+135,sub_fill,0.2,maxw=1150)
    return make
def bg_rad(c0,c1,cy=0.35):
    u,d=rad([(0,c0,1),(1,c1,1)],0.5,cy,0.8); return d+rect(0,0,1500,2100,u)
def art_tree(): return bg_rad("#17395f","#050c22")+stars_field(1500,1400,200,3)+g(tree_decorated(500,70,930,350,7,0.08),"translate(100 110) scale(1.3)")+snowfall(1500,2100,220,4,6)
def art_wreath(): return bg_rad("#8c1028","#35040f")+bokeh(1500,2100,5,["#ffd98a","#ff9a6b"],80)+wreath(750,780,450,5)+text("Noel","script",250,750,830,"#fdf3d9")
def art_village(): return g(S_village(1500,2100,False),"")
def art_botanic():
    out=sky(1500,2100,["#f8f2e6","#eee2ca"]); rnd=random.Random(2)
    out+=g(E_pine_branch(),"translate(-30 -40) scale(1.55)")+g(E_poinsettia("#cc1832",3)(),"translate(330 420) scale(0.84)")+g(E_holly(),"translate(80 850) scale(0.55)")+g(E_holly(),"translate(870 860) scale(0.55) ")
    return out
def art_bauble(): return bg_rad("#0f5c43","#03190f")+bokeh(1500,2100,9,["#ffd98a","#c8ffd9"],90)+bauble(750,760,420,"gold","filigree",string=760)+bauble(330,520,170,"ruby","flake",string=520,seed=2)+bauble(1180,430,140,"pearl","zigzag",string=430,seed=3)
def art_globe(): return bg_rad("#3a2a6e","#0b0824")+bokeh(1500,2100,11,["#ffcf6b","#b8a0ff"],80)+globe_body(750,720,470)+snowfall(1500,1500,200,12,6)
def art_paper(): return g(S_papercut(1500,2100,False),"")
def art_gifts(): return bg_rad("#f9efe0","#e7d2b2")+g(garland_body(1500,130,200,9,8,True,1.2),"")+g(E_star(),"translate(500 340) scale(0.5)")+g(E_gifts(),"translate(30 260) scale(1.45)")
CARDS=[("card-merry-tree","Christmas card: decorated tree",card(art_tree,["Merry Christmas"],"AND A BRIGHT NEW YEAR","#ffe9ac","#e8eefc")),
 ("card-noel-wreath","Christmas card: crimson wreath",card(art_wreath,["Season’s","Greetings"],"WITH THANKS FOR A YEAR TOGETHER","#fdf3d9","#f2d9b0",y=1580)),
 ("card-silent-village","Christmas card: village night",card(art_village,["Peace on Earth"],"WARM WISHES THIS CHRISTMAS","#1c2a58","#2b3b70",y=1780)),
 ("card-poinsettia","Christmas card: poinsettia botanical",card(art_botanic,["Happy","Holidays"],"FROM OUR TEAM TO YOURS","#8d1027","#1d5a3c","#b8903a")),
 ("card-golden-bauble","Christmas card: golden baubles",card(art_bauble,["Warm Wishes"],"HEALTH, HOPE AND GOOD COMPANY","#ffe9ac","#e2f3e6")),
 ("card-snow-globe","Christmas card: snow globe",card(art_globe,["Let it Snow"],"SEASON’S GREETINGS","#fff1c4","#ddd4ff",y=1660)),
 ("card-paper-forest","Christmas card: paper forest",card(art_paper,["Joyeux Noël"],"MERRY CHRISTMAS","#fdf8ec","#d7e8f6",y=1740)),
 ("card-gifts","Christmas card: gifts and garland",card(art_gifts,["With Gratitude"],"THANK YOU AND MERRY CHRISTMAS","#8d1027","#1d5a3c","#b8903a",y=1760))]
# =============== PATTERNS (seamless 800x800) ===============
def tiled(bg,motifs):
    out=rect(0,0,800,800,bg)
    for fn,x,y in motifs:
        body=fn()
        for dx in (-800,0,800):
            for dy in (-800,0,800):
                if -160<x+dx<960 and -160<y+dy<960: out+=g(body,f"translate({x+dx} {y+dy})")
    c=uid(); return f'<defs><clipPath id="{c}"><rect width="800" height="800"/></clipPath></defs><g clip-path="url(#{c})">{out}</g>'
def grid(n=4,step=200,off=True): return [((i*step+(step//2 if off and j%2 else 0)),j*step+100,i+j*n) for j in range(800//step) for i in range(800//step)]
def P_baubles():
    cols=["ruby","gold","emerald","pearl"]; decs=["flake","bands","zigzag","stars"]
    return tiled("#1b0710",[((lambda k=k:bauble(0,8,62,cols[(k+k//4)%4],decs[k%4],seed=k)),x,y) for x,y,k in grid()]+[((lambda:star(0,0,12,"#e8c35a",4,0.2)),x+100,y+100) for x,y,k in grid()])
def P_holly(): return tiled("#f6efe1",[((lambda k=k:holly_sprig(0,0,72,(k*67)%360)),x,y) for x,y,k in grid()]+[((lambda:circle(0,0,7,"#b8903a")),x+100,y+100) for x,y,k in grid()])
def P_flakes(): return tiled("#0d2547",[((lambda k=k:snowflake(0,0,58 if k%2 else 40,k%7+2,"#e8f4ff",0.95)),x,y) for x,y,k in grid()]+[((lambda:circle(0,0,5,"#9cc8ff")),x+100,y+100) for x,y,k in grid()])
def P_trees(): return tiled("#0e3b30",[((lambda k=k:fir_flat(0,62,130 if k%2 else 108,["#4fae7e","#e8c35a","#f4ead2"][k%3])+star(0,-76 if k%2 else -54,11,"#e8c35a")),x,y) for x,y,k in grid()])
def P_canes(): return tiled("#b3122c",[((lambda k=k:candy_cane(-20,0,150,35 if k%2 else -35)),x,y) for x,y,k in grid()]+[((lambda:snowflake(0,0,22,5,"#ffe4e4",0.85)),x+100,y+100) for x,y,k in grid()])
def P_gifts():
    pal=[("#b3122c","#e8c35a","dots"),("#0f5c43","#f4ead2","stripes"),("#1b3f86","#dfe6f4","flakes")]
    return tiled("#efe3cc",[((lambda k=k:gift(-52,-38,104,94,*pal[k%3])),x,y) for x,y,k in grid()])
PATTERNS=[("wrap-baubles","Bauble wrapping paper",P_baubles),("wrap-holly","Holly wrapping paper",P_holly),("wrap-snowflakes","Snowflake wrapping paper",P_flakes),
 ("wrap-trees","Fir tree wrapping paper",P_trees),("wrap-candy-canes","Candy cane wrapping paper",P_canes),("wrap-gifts","Gift wrapping paper",P_gifts)]
# =============== LOOPS (1920x1080, SMIL) ===============
def falling(W,H,n,seed,dur):
    rnd=random.Random(seed); out=""
    for _ in range(n):
        x=rnd.uniform(0,W); r=rnd.uniform(1.5,6); d=dur/rnd.choice((1,1,2)); sway=rnd.uniform(10,40)*rnd.choice((-1,1))
        out+=f'<circle r="{f(r)}" fill="#ffffff" opacity="{rnd.uniform(0.35,0.9):.2f}"><animateMotion path="M{f(x)} -20q{f(sway)} {H*0.25:.0f} 0 {H*0.5+20:.0f}t0 {H*0.5+20:.0f}" dur="{d}s" begin="-{rnd.uniform(0,d):.2f}s" repeatCount="indefinite"/></circle>'
    return out
def twinkle(points,seed,col="#ffe9a8",r=34,dur=(1.0,2.0,4.0)):
    rnd=random.Random(seed); out=""
    for x,y in points:
        d=rnd.choice(dur); b=rnd.uniform(0,d)
        out+=f'<g opacity="0"><animate attributeName="opacity" values="0;1;0" dur="{d}s" begin="-{b:.2f}s" repeatCount="indefinite"/>{glow(x,y,r,col,0.95)}{star(x,y,r*0.42,"#fffdf2",4,0.14)}</g>'
    return out
def L_village(): return S_village(1920,1080,True,snow=False)+falling(1920,1080,300,3,8)
def L_tree():
    rnd=random.Random(4); base=1080*0.72+130+60; cx=1920*0.73
    pts=[(cx+rnd.uniform(-1,1)*(20+200*t),base-640+640*t*0.93) for t in [rnd.uniform(0.08,0.95) for _ in range(46)]]
    return S_aurora(1920,1080,True)+twinkle(pts,5)+falling(1920,1080,90,6,8)
def L_window():
    wx,wy,ww,wh=1920*0.52,1080*0.09,1920*0.4,1080*0.68; s=wy+wh; out=S_window(1920,1080,True)
    for k,(t,hh,w) in enumerate(((0.11,150,46),(0.2,100,40),(0.87,130,44))):
        x=wx+ww*t; y=s-hh-w*0.85
        out+=f'<g opacity="0.5"><animate attributeName="opacity" values="0.25;0.8;0.4;0.65;0.25" dur="{[2,1.6,4][k]}s" repeatCount="indefinite"/>{glow(x,y,w*2.6,"#ffb74d",0.75)}</g>'
    c=uid(); return out+f'<defs><clipPath id="{c}"><rect x="{f(wx+20)}" y="{f(wy+120)}" width="{f(ww-40)}" height="{f(wh-150)}"/></clipPath></defs><g clip-path="url(#{c})">{g(falling(int(ww),int(wh),90,7,8),f"translate({f(wx)} {f(wy)})")}</g>'
def L_baubles():
    u,d=rad([(0,"#7c0d25",1),(1,"#2a0410",1)],0.68,0.4,0.85); out=d+rect(0,0,1920,1080,u)+bokeh(1920,1080,8,["#ffcf6b","#ff8c6b","#ffe9b0"])
    cols=["ruby","gold","ruby","pearl","gold","ruby","emerald"]
    for i,(x,y,r) in enumerate([(1000,330,88),(1150,560,130),(1330,270,70),(1450,470,165),(1650,330,100),(1780,620,82),(1600,720,56)]):
        a=2.4+i%3*0.7
        out+=f'<g>{bauble(x,y,r,cols[i],["flake","filigree","bands","plain","stars","zigzag","bands"][i],string=y,seed=i)}<animateTransform attributeName="transform" type="rotate" values="{-a} {x} -20;{a} {x} -20;{-a} {x} -20" calcMode="spline" keyTimes="0;0.5;1" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" dur="{[4,8,4,8,4,8,4][i]}s" repeatCount="indefinite"/></g>'
    rnd=random.Random(3); out+=needles([[(800+i*60,rnd.uniform(-10,46)) for i in range(20)]],rnd,95,6,GREENS,0.05,3.6)
    return out+twinkle([(rnd.uniform(850,1880),rnd.uniform(90,980)) for _ in range(30)],9,r=26)
LOOPS=[("snowfall-village","Snow falling over a moonlit village",L_village),("twinkling-tree","Tree lights twinkling under an aurora",L_tree),("candlelit-window","Flickering candles and snow at a window",L_window),("swaying-baubles","Baubles swaying with glints of light",L_baubles)]
# =============== output ===============
TE="teamwork-and-community"; HE="heritage-and-tradition"; AR="creativity-and-arts"; GR="growth-and-renewal"; DI="dialogue-and-collaboration"
def build():
    shutil.rmtree(OUT,ignore_errors=True); index=[]
    def write(sub_,name,w,h,fn,desc,use,values,form=""):
        os.makedirs(f"{OUT}/{sub_}",exist_ok=True); reset(); fname=f"{name}{'--'+form if form else ''}.svg"
        open(f"{OUT}/{sub_}/{fname}","w",encoding="utf-8").write(svg(w,h,fn()))
        index.append(dict(file=f"{sub_}/{fname}",name=name,type=sub_,form=form or sub_,width=w,height=h,description=desc,culture_values=values,suggested_use=use,origin="original artwork generated by tools/xmas_kit.py"))
    for n,d,fn in ELEMENTS: write("elements",n,1000,1000,fn,d,"transparent layer for invitations, banners and animation",[AR,HE])
    for n,d,fn in SCENES:
        write("scenes",n,1920,1080,lambda:fn(1920,1080,True),d,"holiday login screen: art right, form left",[HE,TE],"desktop")
        write("scenes",n,1080,1920,lambda:fn(1080,1920,False),d,"mobile splash: art top, form bottom",[HE,TE],"mobile")
    for n,d,fn in CARDS: write("cards",n,1500,2100,fn,d,"greeting card for staff, clients and partners",[TE,DI])
    for n,d,fn in PATTERNS: write("patterns",n,800,800,fn,d,"seamless tile for wrapping, backgrounds and merchandise",[AR,HE])
    for n,d,fn in LOOPS: write("loops",n,1920,1080,fn,d,"animated holiday login background",[HE,GR])
    json.dump(index,open(OUT+"/kit.json","w"),indent=1,ensure_ascii=False)
    print(len(index),dict(collections.Counter(r["type"] for r in index)))
if __name__=="__main__": build()
