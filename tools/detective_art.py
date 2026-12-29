"""Drawing primitives and transparent elements for the detective collection (SVG strings): ink contours, flat colour and
engraved hatching, like a coloured wood engraving. Every element is drawn in a 1000 x 1000 box. Deterministic."""
import os, sys, json, math, random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sisyphus_art import f,f2,lerp,mix,lin,rad,rect,circle,path,poly,g,glow,smooth,sm,rot,add,uid,reset,speckle,TAU
import sisyphus_kit as SK
SK.FAM.update({"fell":"IM+Fell+English+SC","fellr":"IM+Fell+English","felli":"IM+Fell+English:ital@1","type":"Special+Elite","deco":"Limelight","fat":"Abril+Fatface","black":"UnifrakturMaguntia","hand":"Reenie+Beanie","slab":"Alfa+Slab+One","sans":"Oswald:wght@600","light":"Oswald:wght@400"})
text,twidth,wraptext,svg=SK.text,SK.twidth,SK.wraptext,SK.svg
INK="#161a22"; PAPER="#f0e6cf"; CREAM="#f8f1df"; GAS="#f4bb4e"; BLOOD="#93271f"; FOG="#9fb0ab"; NIGHT="#1c2834"; BRASS="#c2913f"; BRASS_D="#7d5520"; BRASS_L="#f0d089"
WOOD="#7a4324"; WOOD_D="#4a2513"; WOOD_L="#b0703f"; STEEL="#8f9ba3"; STEEL_D="#4d5862"; STEEL_L="#dfe6e8"; TWEED="#b39a6b"; TWEED_D="#7d6842"; SKIN="#e9c9a4"; SKIN_D="#b98a62"; COAT="#3b3a3f"; COAT_D="#24242a"
PRINTS=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"detective_prints.json")))
def shp(d,fill,w=8,stroke=INK,op=1,extra=""): return path(d,fill,stroke,w,op,extra)
def line(d,w=5,col=INK,op=1,extra=""): return path(d,"none",col,w,op,extra)
def hat(d,ang=45,gap=13,w=3.6,col=INK,op=0.6):
    """Engraved hatching over the area d."""
    i=uid(); return f'<defs><pattern id="{i}" width="{gap}" height="{gap}" patternUnits="userSpaceOnUse" patternTransform="rotate({ang})"><rect width="{gap}" height="{w}" fill="{col}"/></pattern></defs><path d="{d}" fill="url(#{i})" opacity="{op}"/>'
def clip(d,body): i=uid(); return f'<defs><clipPath id="{i}"><path d="{d}"/></clipPath></defs><g clip-path="url(#{i})">{body}</g>'
def tile(w,h,body,ang=0,sc=1): i=uid(); return f"url(#{i})",f'<defs><pattern id="{i}" width="{w}" height="{h}" patternUnits="userSpaceOnUse" patternTransform="rotate({ang}) scale({sc})">{body}</pattern></defs>'
def tweed(base=TWEED,dark=TWEED_D,over="#8c2f22",s=46,ang=0):
    h=s/2; return tile(s,s,rect(0,0,s,s,base)+rect(0,0,h,s,dark,op=0.45)+rect(0,0,s,h,dark,op=0.45)+rect(h*1.44,0,2.6,s,over,op=0.75)+rect(0,h*1.44,s,2.6,over,op=0.75)+"".join(line(f"M{x} {s}L{x+s} 0M{x-s} {s}L{x} 0",1.1,INK,0.22) for x in range(0,int(s),7)),ang)
def ell(cx,cy,rx,ry): return f"M{f(cx-rx)} {f(cy)}A{f(rx)} {f(ry)} 0 1 1 {f(cx+rx)} {f(cy)}A{f(rx)} {f(ry)} 0 1 1 {f(cx-rx)} {f(cy)}Z"
def rr(x,y,w,h,r=0): return f"M{f(x+r)} {f(y)}H{f(x+w-r)}Q{f(x+w)} {f(y)} {f(x+w)} {f(y+r)}V{f(y+h-r)}Q{f(x+w)} {f(y+h)} {f(x+w-r)} {f(y+h)}H{f(x+r)}Q{f(x)} {f(y+h)} {f(x)} {f(y+h-r)}V{f(y+r)}Q{f(x)} {f(y)} {f(x+r)} {f(y)}Z"
_seen=set(); _reset0=reset
def reset(): _reset0(); _seen.clear()
def print_(kind,x,y,s,col=INK,op=1,r=0):
    """A fingerprint, centred. Each kind is written once per file and then reused."""
    d="" if kind in _seen else f'<defs><path id="fp-{kind}" d="{PRINTS[kind]}" fill-rule="evenodd"/></defs>'; _seen.add(kind)
    return d+f'<use href="#fp-{kind}" transform="translate({f(x)} {f(y)}) rotate({r}) scale({s/1000:.4f}) translate(-500 -500)" fill="{col}" opacity="{op}"/>'
def ragged(x,y,w,h,seed,j=5,n=16,sides="tblr"):
    """Rectangle with torn edges on the named sides."""
    r=random.Random(seed); J=lambda s:r.uniform(-j,j) if s in sides else 0
    P=[(x+w*i/n,y+J("t")) for i in range(n)]+[(x+w+J("r"),y+h*i/n) for i in range(n)]+[(x+w-w*i/n,y+h+J("b")) for i in range(n)]+[(x+J("l"),y+h-h*i/n) for i in range(n)]
    return "M"+"L".join(f"{f(a)} {f(b)}" for a,b in P)+"Z"
def cyl(c,l,d,horizontal=True): return lin([(0,d,1),(0.3,c,1),(0.45,l,1),(0.6,c,1),(1,d,1)],0,0,0 if horizontal else 1,1 if horizontal else 0)
def scribble(x,y,w,n,gap,col=INK,seed=1,lw=4,op=0.8):
    """Handwriting that says nothing."""
    r=random.Random(seed); out=""
    for i in range(n):
        q=x; d=""; W=w*(1 if i<n-1 else 0.55)
        while q<x+W-20:
            L=r.uniform(30,90); L=min(L,x+W-q); m=max(2,int(L/9)); d+="M"+" ".join(f"{f(q+L*k/m)} {f(y+i*gap+(-1)**k*r.uniform(2,gap*0.22))}" for k in range(m+1)); q+=L+r.uniform(12,20)
        out+=line(d,lw,col,op)
    return out
# ================= the detective's tools =================
def magnifier(lens=True,view=""):
    u,d=lin([(0,BRASS_L,1),(0.4,BRASS,1),(1,BRASS_D,1)],0,0,1,1); w,d2=cyl(WOOD,WOOD_L,WOOD_D); c=(385,385)
    h=g(d2+shp(rr(330,-28,56,56,4),u,8)+shp(rr(384,-40,38,80,8),u,8)+shp("M420 -36C470 -52 520 -50 700 -44C770 -42 792 -30 792 0C792 30 770 42 700 44C520 50 470 52 420 36Z",w,9)+hat("M430 8C520 20 700 18 790 4C788 30 770 42 700 44C520 50 470 52 422 36Z",20,11,3.2)+line("M470 -26C560 -34 660 -30 720 -26",6,"#e2aa74",0.8)+line("M735 -43V43M752 -40V40",4),f"translate({c[0]} {c[1]}) rotate(45)")
    gl,d3=rad([(0,"#ffffff",0.10),(0.75,"#bfe0e4",0.24),(1,"#5e98a5",0.42)]); L=(d3+circle(*c,286,gl)+path("M190 300A215 215 0 0 1 330 176",stroke="#ffffff",w=26,op=0.75)+path("M165 372A222 222 0 0 1 170 352",stroke="#ffffff",w=22,op=0.7)+path("M590 470A225 225 0 0 1 500 578",stroke="#ffffff",w=13,op=0.45)) if lens else ""
    ring=f'<path fill-rule="evenodd" d="{ell(*c,330,330)}{ell(*c,278,278)}" fill="{u}" stroke="{INK}" stroke-width="9"/>'+line(ell(*c,304,304),3.5,BRASS_D,0.8)+path("M108 250A310 310 0 0 1 250 108",stroke="#fff3cf",w=9,op=0.85)
    return d+h+view+L+ring
def calabash(smoke=False):
    u,d=lin([(0,"#e0a14e",1),(0.55,"#b96f2b",1),(1,"#7a3f17",1)],1,0,0,1); m,d2=lin([(0,CREAM,1),(1,"#cdbb95",1)],0,0,1,0.4); body="M676 330C690 520 640 668 536 688C462 700 384 660 322 566L268 604C350 742 456 822 590 812C800 796 908 560 912 330Z"
    out=d+d2+shp(body,u,10)+hat("M912 330C908 560 800 796 590 812C456 822 350 742 268 604L286 592C380 720 480 764 584 750C740 730 828 560 842 330Z",-35,13,4)+line("M716 380C722 520 690 640 610 706",9,"#f6cf8d",0.75)
    out+=shp("M650 300C650 250 720 226 794 226C868 226 938 250 938 300C938 338 868 360 794 360C720 360 650 338 650 300Z",m,10)+shp(ell(794,284,98,34),"#3a2318",7)+line("M690 330C740 348 850 348 900 328",5,"#a48d62",0.8)
    k,d3=lin([(0,"#3a3f4a",1),(0.5,INK,1),(1,"#0c0e13",1)]); out+=d3+shp("M330 562C280 470 218 380 128 330C112 322 92 328 86 344C80 360 88 376 104 384C176 420 226 492 270 606Z",k,8)+shp("M340 556L262 612L244 580L322 526Z",STEEL_L,8)+line("M262 560L280 592M300 534L318 566",3.5)+line("M140 350C196 388 240 440 280 508",6,"#7c8794",0.7)
    return out
def claypipe():
    m,d=lin([(0,"#fffaf0",1),(1,"#cdbfa4",1)]); return g(d+shp("M60 520L690 610C720 616 742 640 760 668C776 690 800 690 822 672C868 632 884 540 878 452L748 440C752 500 744 556 706 566L64 492C46 490 44 516 60 520Z",m,9)+shp(ell(813,448,66,20),"#4a3626",7)+hat("M700 612C730 618 744 642 760 668C776 690 800 690 822 672C868 632 884 540 878 452L846 450C850 560 820 640 786 640C764 640 748 586 706 580Z",-50,11,3.2,INK,0.5)+line("M120 512L640 586",3,"#a5957a",0.8)+shp("M752 676L742 716L770 690Z",m,7),"translate(20 -40)")
def briar():
    w,d=lin([(0,"#a4562b",1),(0.6,"#6d2f15",1),(1,"#3e170a",1)],0,0,1,1); k,d2=lin([(0,"#434957",1),(1,"#0c0e13",1)])
    return d+d2+shp("M452 604L118 540C92 534 74 520 78 500C82 482 104 480 126 486L470 540Z",k,8)+shp("M440 536L476 542L466 608L430 602Z",BRASS,8)+shp("M470 540C540 550 590 548 606 500L612 330C614 306 636 296 740 296C846 296 872 306 872 332C876 470 872 620 812 690C764 742 680 736 620 692C570 654 520 620 464 608Z",w,10)+hat("M872 332C876 470 872 620 812 690C764 742 680 736 620 692C640 700 740 700 780 600C806 530 812 420 806 320Z",-40,12,3.6)+shp(ell(742,322,128,30),"#24100a",8)+line("M640 370C638 440 634 500 622 536",9,"#d58a55",0.7)+line("M130 506L430 556",5,"#8a93a3",0.6)
def deerstalker():
    t,d=tweed(s=52); t2,d2=tweed("#a18857","#6d5936",s=52,ang=18); crown="M206 610C196 400 350 236 524 236C700 236 836 392 830 610C700 640 330 640 206 610Z"
    peak=lambda: shp("M770 572C862 584 940 636 968 716C974 734 960 742 944 736C880 706 800 690 690 690C640 690 620 640 640 610Z",t2,10)
    out=d+d2+g(peak()+hat("M968 716C974 734 960 742 944 736C880 706 800 690 690 690L700 660C800 660 900 680 968 716Z",20),"translate(1036 0) scale(-1 1)")+shp(crown,t,10)+hat("M206 610C196 400 350 236 524 236C380 260 280 400 290 624Z",60,12,3.4)+line("M524 236C470 330 440 450 446 634",5,INK,0.7)
    out+=peak()+hat("M968 716C974 734 960 742 944 736C880 706 800 690 690 690L690 664C800 664 900 680 968 716Z",20)
    out+=shp("M352 636C330 500 380 340 520 262C660 330 716 490 700 636C590 652 460 652 352 636Z",t2,10)+hat("M520 262C660 330 716 490 700 636L640 642C650 500 610 360 520 262Z",-60,12,3.4)+line("M390 610C376 500 410 380 510 304",4,CREAM,0.4)
    bow=shp("M520 250C470 190 400 180 384 214C376 250 450 270 520 256Z",BLOOD,8)+shp("M526 250C576 190 646 180 662 214C670 250 596 270 526 256Z",BLOOD,8)+shp("M512 256C490 300 470 330 440 350L470 356C500 330 520 300 528 262Z",BLOOD,7)+shp("M530 258C556 300 580 320 610 336L586 350C556 330 530 300 520 262Z",BLOOD,7)+circle(523,252,22,"#6f1812",1,f'stroke="{INK}" stroke-width="7"')
    return out+bow
def bowler():
    u,d=lin([(0,"#5a4636",1),(1,"#2a1e17",1)],0,0,1,1); dome="M250 630C240 430 300 260 500 260C700 260 760 430 750 630Z"
    return d+shp("M70 580C60 700 300 740 500 740C700 740 940 700 930 580C900 560 860 580 820 610C740 650 260 650 180 610C140 580 100 560 70 580Z",u,10)+shp(dome,u,10)+shp("M248 640C246 600 246 570 248 540C400 580 600 580 752 540C754 570 754 600 752 640C600 676 400 676 248 640Z",INK,6)+hat("M750 540C750 430 720 260 500 260C620 300 670 420 672 556Z",60,12,3.4,INK,0.75)+line("M330 480C340 390 380 330 450 306",12,"#a88a70",0.7)+shp("M262 560L300 572V646L262 638ZM240 590L320 610V640L240 616Z",INK,4)+line("M110 640C260 700 740 700 890 640",5,"#a88a70",0.5)
def tophat():
    u,d=lin([(0,"#4a4f5e",1),(0.35,"#2a2e39",1),(1,"#12141b",1)],0,0,1,0); body="M286 250C400 226 600 226 714 250C700 400 706 560 722 700C600 740 400 740 278 700C294 560 300 400 286 250Z"
    return d+shp("M70 680C60 780 260 830 500 830C740 830 940 780 930 680C890 650 850 670 800 700C700 760 300 760 200 700C150 670 110 650 70 680Z",u,10)+shp(body,u,10)+shp("M288 590C400 630 600 630 712 590C714 630 718 670 722 706C600 746 400 746 278 706C282 670 286 630 288 590Z",BLOOD,7)+shp(ell(500,250,214,34),"#3a3f4c",9)+line("M350 300C344 400 344 480 340 580M388 306C384 380 384 440 382 520",12,"#8d95a8",0.6)+hat("M714 250C700 400 706 560 722 700C690 716 650 724 620 728C640 560 640 400 640 262Z",70,12,3.6,"#000000",0.7)
def fedora():
    u,d=lin([(0,"#8b8379",1),(0.6,"#5d564f",1),(1,"#37322e",1)],0,0,0.6,1)
    return d+shp("M40 640C120 560 260 560 340 590L720 590C800 570 900 590 962 660C980 690 940 720 880 716C760 700 640 740 500 746C340 752 180 740 90 700C40 690 20 670 40 640Z",u,10)+shp("M276 632C250 470 300 300 402 268C450 254 470 296 510 300C556 300 590 254 640 270C730 300 760 460 742 632C600 670 400 670 276 632Z",u,10)+shp("M272 636C268 600 268 560 272 520C400 566 620 566 748 516C750 560 748 600 744 636C600 676 400 676 272 636Z",INK,6)+hat("M640 270C730 300 760 460 748 516C710 532 670 542 640 546C660 460 650 340 560 296C590 286 610 262 640 270Z",60,12,3.6)+hat("M880 716C760 700 640 740 500 746C340 752 180 740 90 700C300 720 500 720 620 700C740 680 860 690 940 690Z",10,12,3.6)+line("M450 300C430 340 420 390 424 450",9,INK,0.6)+line("M320 460C326 390 350 330 390 306",11,"#cbc2b4",0.6)+line("M80 650C150 610 230 600 300 612",8,"#cbc2b4",0.5)+shp("M300 560L350 572V640L300 632Z","#30343f",4)
def violin():
    w,d=lin([(0,"#d98a45",1),(0.45,"#a9541f",1),(1,"#5d230c",1)],0,0,1,0.6); half="M0 -206C54 -210 112 -190 116 -136C118 -100 94 -80 98 -60L112 -46C90 -24 72 -8 72 12C72 32 92 44 114 58L104 74C126 94 148 120 146 158C142 216 76 226 0 224"
    body=half+"C-76 226 -142 216 -146 158C-148 120 -126 94 -104 74L-114 58C-92 44 -72 32 -72 12C-72 -8 -90 -24 -112 -46L-98 -60C-94 -80 -118 -100 -116 -136C-112 -190 -54 -210 0 -206Z"
    fh=lambda s:line(f"M{s*62} -22C{s*40} -30 {s*40} 0 {s*56} 20C{s*72} 40 {s*70} 66 {s*48} 60",5.5)+circle(s*60,-16,6,INK)+circle(s*52,56,6,INK)
    v=shp(body,w,5)+hat("M0 224C-76 226 -142 216 -146 158C-148 120 -126 94 -104 74L-114 58C-92 44 -72 32 -72 12C-72 -8 -90 -24 -112 -46L-98 -60C-94 -80 -118 -100 -116 -136C-108 -100 -78 -80 -76 -50C-74 -20 -48 0 -48 24C-48 60 -96 90 -106 140C-110 190 -60 212 0 212Z",45,7,2)+path(body,"none","#2a0f06",1.4,0.8,'transform="scale(0.93)"')+fh(1)+fh(-1)
    v+=shp("M-13 -400L13 -400L20 -60L-20 -60Z","#1b1d24",3.5)+shp("M-18 -404C-26 -430 -26 -470 -14 -500C-30 -510 -26 -548 4 -546C34 -544 34 -508 16 -500C26 -470 26 -430 18 -404Z",w,4)+line("M4 -534C-10 -534 -10 -516 4 -516C12 -516 12 -526 4 -526",3)+"".join(shp(rr(x,y,30,9,4),"#1b1d24",2.5) for x,y in((-54,-478),(24,-464),(-54,-446),(24,-432)))
    v+=shp("M-26 120L26 120L14 206L-14 206Z","#1b1d24",3.5)+shp("M-34 36L34 36L28 24C10 14 -10 14 -28 24Z","#e6c48c",3)+"".join(line(f"M{x*0.5:.1f} -404L{x} 26L{x*0.7:.1f} 124",1.5,"#f3ead2") for x in(-12,-4,4,12))+shp("M-60 206C-40 176 -110 170 -116 196C-104 222 -80 224 -60 206Z","#1b1d24",3)
    bow=line("M0 -560C10 -300 10 100 0 430",9,"#6b2f14")+line("M-13 -548V400",4,"#f3ead2")+shp("M-20 -566L6 -574L6 -540L-16 -544Z","#6b2f14",3)+shp("M-24 372H6V424H-18Z","#1b1d24",3)+rect(-6,424,12,30,STEEL_L,2)
    return d+g(bow,"translate(705 505) rotate(-6) scale(0.86)")+g(v,"translate(395 640) rotate(-28) scale(1.24)")
def watch(h=8,m=31,open_=True):
    u,d=lin([(0,BRASS_L,1),(0.5,BRASS,1),(1,BRASS_D,1)],0,0,1,1); c=(500,590); out=d
    out+=f'<path d="{ell(500,160,74,80)}" fill="none" stroke="{INK}" stroke-width="44"/><path d="{ell(500,160,74,80)}" fill="none" stroke="{BRASS}" stroke-width="26"/>'+shp(rr(462,222,76,56,10),u,8)+"".join(line(f"M{x} 230V270",3) for x in(478,493,508,523))
    out+=circle(*c,328,u,1,f'stroke="{INK}" stroke-width="10"')+circle(*c,296,BRASS_D)+circle(*c,280,CREAM,1,f'stroke="{INK}" stroke-width="6"')+line(ell(*c,262,262),3)+line(ell(*c,250,250),1.6)
    for i in range(60): a=i*6*TAU/360; r0=250 if i%5 else 236; out+=line(f"M{f(c[0]+r0*math.sin(a))} {f(c[1]-r0*math.cos(a))}L{f(c[0]+262*math.sin(a))} {f(c[1]-262*math.cos(a))}",2 if i%5 else 5)
    for i,s in enumerate("XII I II III IIII V VI VII VIII IX X XI".split()):
        a=i*30; out+=g(text(s,"caps",46,0,16,INK),f"translate({f(c[0]+202*math.sin(math.radians(a)))} {f(c[1]-202*math.cos(math.radians(a)))}) rotate({a if not 90<a<270 else a+180})")
    out+=circle(c[0],c[1]+106,50,"#e9ddbf",1,f'stroke="{INK}" stroke-width="3"')+line(f"M{c[0]} {c[1]+106}l22 -30",4)
    H=lambda a,L,w: g(shp(f"M{-w} 30L{-w*0.6:.1f} 0C{-w*2.2:.1f} {-L*0.55:.0f} {-w} {-L*0.7:.0f} 0 {-L}C{w} {-L*0.7:.0f} {w*2.2:.1f} {-L*0.55:.0f} {w*0.6:.1f} 0L{w} 30Z","#25406b",3),f"translate({c[0]} {c[1]}) rotate({a})")
    out+=H((h%12)*30+m*0.5,150,9)+H(m*6,222,7)+circle(*c,14,BRASS,1,f'stroke="{INK}" stroke-width="4"')+path("M270 470A262 262 0 0 1 400 350",stroke="#ffffff",w=22,op=0.55)+path("M196 540A310 310 0 0 1 330 330",stroke="#fff3cf",w=8,op=0.8)
    return out
def bullseye(lit=True):
    k,d=cyl("#3c434d","#8b96a1","#15181e",False); u,d2=lin([(0,BRASS_L,1),(0.5,BRASS,1),(1,BRASS_D,1)],0,0,1,1); l,d3=rad([(0,"#fffbe6",1),(0.5,"#ffd978",1),(1,"#d98a24",1)],0.42,0.4,0.6)
    out=d+d2+d3+f'<path d="M330 420C180 430 170 720 330 740" fill="none" stroke="{INK}" stroke-width="38"/><path d="M330 420C180 430 170 720 330 740" fill="none" stroke="#59636e" stroke-width="20"/>'
    out+=shp("M400 236C400 190 440 160 500 160C560 160 600 190 600 236Z",k,8)+shp("M360 300L400 236H600L640 300Z",k,8)+"".join(circle(x,268,9,GAS if lit else INK,1,f'stroke="{INK}" stroke-width="4"') for x in(430,465,500,535,570))+shp("M320 356L356 300H644L680 356Z",k,8)+line("M440 200H560",4)
    out+=shp(rr(316,356,368,470,18),k,10)+shp(rr(296,816,408,54,12),k,10)+hat("M600 366H684V812H600Z",45,13,4,"#000000",0.7)+line("M344 390V790",9,"#c3ccd3",0.6)
    return out+shp(ell(500,590,166,166),u,9)+shp(ell(500,590,132,132),l if lit else "#7d8c90",7)+path("M412 540A100 100 0 0 1 470 494",stroke="#ffffff",w=20,op=0.9)+line("M500 458A132 132 0 0 1 632 590",5,BRASS_D,0.8)
def beam(): u,d=lin([(0,"#ffe08a",0.75),(1,"#ffe08a",0)],0,0,1,0); return d+path("M60 460L960 200V800L60 540Z",u)
# ================= clues and case papers =================
def paper(d,fill=PAPER,w=7,seed=1,sh=True): return shp(d,fill,w)+clip(d,speckle(1000,1000,seed,120,["#8a6b3c","#5d4527"],(0.8,2.4),(0.08,0.3)))
def fingerprint(kind): return lambda: print_(kind,500,500,980)
def print_card():
    out=paper(rr(110,150,780,700,14),"#efe3c6",8,3)+text("FINGER PRINTS","type",54,500,226,INK,0.06)+line("M150 252H850",4)
    for i,(k,n) in enumerate(zip(["loop","whorl","arch","double-loop","tented-arch"],["THUMB","FORE","MIDDLE","RING","LITTLE"])):
        x=150+i*140; out+=line(f"M{x} 290H{x+140}V560H{x}Z",4)+print_(k,x+70,430,232,"#20242e",0.9)+text(n,"type",25,x+70,598,INK)
    return out+line("M150 640H850M150 700H850M150 760H850M560 640V810",3,INK,0.6)+text("NAME","type",24,160,676,INK,anchor="start")+text("CASE No.","type",24,576,676,INK,anchor="start")+text("TAKEN BY","type",24,160,736,INK,anchor="start")+text("DATE","type",24,576,736,INK,anchor="start")+print_("loop",742,772,150,BLOOD,0.8,18)
def boot(x=0,y=0,s=1,flip=False,col=INK,op=1):
    sole="M500 90C620 86 690 190 690 330C690 440 640 520 640 600L360 612C360 520 300 440 306 320C312 190 380 94 500 90Z"; heel="M364 660L640 648C650 740 646 820 610 868C570 910 440 912 402 872C366 826 360 744 364 660Z"
    holes=[(500,130),(420,170),(580,166),(366,236),(636,232),(346,310),(654,310),(360,390),(642,390),(384,466),(618,466),(394,540),(606,540),(500,250),(460,320),(540,320),(500,390),(410,700),(596,692),(404,770),(606,766),(440,836),(572,832),(506,858)]
    d=sole+heel+"".join(ell(a,b,12,12) for a,b in holes)+rr(430,440,140,16,8)+rr(436,480,128,16,8)+rr(440,520,120,16,8)+rr(460,730,84,70,10)
    return f'<path transform="translate({f(x)} {f(y)}) scale({-s if flip else s} {s}) translate(-500 -500)" d="{d}" fill="{col}" fill-rule="evenodd" opacity="{op}"/>'
def bootprint(): return boot(500,500,1.08,col="#4a3626")
def trail(): return "".join(g(boot(0,0,0.24,i%2==1,"#4a3626",round(0.95-i*0.1,2)),f"translate({f(170+i*96+(34 if i%2 else -34))} {f(850-i*100+(26 if i%2 else -26))}) rotate({38+i*2})") for i in range(8))
def paw():
    T=[(252,412,82,126,-24),(410,268,86,136,-8),(590,268,86,136,8),(748,412,82,126,24)]; out=""
    for x,y,a,b,r in T: out+=g(path(ell(0,0,a,b),"#3a2a20")+path(f"M-20 {-b-8}C-22 {-b-52} -4 {-b-86} 4 {-b-96}C14 {-b-70} 22 {-b-40} 20 {-b-8}Z","#3a2a20"),f"translate({x} {y}) rotate({r})")
    return out+path("M500 470C600 470 640 560 716 630C792 704 764 830 660 836C600 840 560 812 500 812C440 812 400 840 340 836C236 830 208 704 284 630C360 560 400 470 500 470Z","#3a2a20")
def envelope(seal=True):
    out=paper(rr(90,240,820,540,10),"#ead9b4",9,5)+line("M96 772L420 500M904 772L580 500",5,"#8a6b3c",0.8)+shp("M94 246H906L540 540C516 560 484 560 460 540Z","#f3e6c8",8)+hat("M94 246L460 540C484 560 516 560 540 540L906 246L540 580C516 600 484 600 460 580Z",0,12,3,"#8a6b3c",0.7)
    if seal:
        r=random.Random(4); P=[(500+(92+r.uniform(-9,13))*math.cos(i*TAU/22),556+(92+r.uniform(-9,13))*math.sin(i*TAU/22)) for i in range(22)]
        out+=shp(smooth(P),BLOOD,8)+circle(500,556,64,"#7a1c16",1,f'stroke="#5a120e" stroke-width="6"')+text("M","fell",92,500,588,"#c4574b")+path("M424 520A84 84 0 0 1 470 478",stroke="#e08a7d",w=9,op=0.8)
    return out
def telegram(): return paper(ragged(100,200,800,600,3,4,30,"b"),"#e9cf8e",8,7)+text("POST OFFICE TELEGRAPHS","fell",56,500,286,INK,0.04,maxw=720)+line("M130 312H870M130 320H870",3)+text("Handed in at","felli",30,150,366,INK,anchor="start")+text("Received at","felli",30,560,366,INK,anchor="start")+line("M330 368H530M716 368H850M130 392H870",2.5,INK,0.7)+"".join(text(t,"type",50,150,468+i*82,"#2a3a6b",anchor="start")+line(f"M130 {486+i*82}H870",2,INK,0.35) for i,t in enumerate(["COME AT ONCE STOP","BRING THE LENS STOP","TELL NO ONE STOP"]))+circle(760,690,74,"none",1,'stroke="#93271f" stroke-width="6" opacity="0.8"')+circle(760,690,52,"none",1,'stroke="#93271f" stroke-width="4" opacity="0.8"')+g(text("LONDON W","type",26,0,9,"#93271f"),"translate(760 690) rotate(-16)")
def newspaper():
    out=shp("M150 130L880 110L896 860L166 884Z","#d8ccae",7)+paper("M110 120L840 96L858 850L128 876Z","#efe6cf",8,9); b=text("The Evening Lamp","black",104,0,0,INK,maxw=640)+line("M-330 24H330M-330 32H330",3)+text("LATE EDITION","fell",24,-326,58,INK,anchor="start")+text("ONE PENNY","fell",24,326,58,INK,anchor="end")+line("M-330 70H330",2)+text("JEWEL VANISHES","slab",70,0,148,INK,maxw=650)+text("LOCKED ROOM BAFFLES POLICE","sans",44,0,204,INK,maxw=640)+line("M-330 226H330",2)
    b+=rect(-104,250,208,236,"#cbbf9f",0,1,f'stroke="{INK}" stroke-width="4"')+print_("whorl",0,368,220,INK,0.85)
    r=random.Random(2)
    for c,(x,w,y0,y1) in enumerate(((-326,196,250,560),(130,196,250,560),(-98,196,510,560))):
        y=y0
        while y<y1: b+=rect(x,y,w*(1 if r.random()<0.85 else r.uniform(0.4,0.8)),7,INK,0,0.55); y+=17
    b+=line("M-330 566H330",2.5)+text("CONSULTING DETECTIVE WANTED","fell",32,0,602,INK)
    return out+g(b,"translate(480 212) rotate(-1.8)")
def ransom():
    r=random.Random(11); out=paper(ragged(120,160,760,680,8,6,22),"#f1ead9",7,12); F=["slab","fat","type","sans","fell","deco","fellr"]; C=[("#93271f",CREAM),(CREAM,INK),(INK,CREAM),("#d9a441",INK),("#5d7f86",CREAM),("#e6d7ae","#93271f"),("#c9c1ad",INK)]
    for row,(w,y,s) in enumerate((("BRING",300,122),("THE LAST",436,96),("BISCUIT",572,116),("OR ELSE",706,104))):
        W=[(c,F[r.randrange(7)],s*r.uniform(0.82,1.12)) if c!=" " else (c,None,s*0.45) for c in w]; ws=[twidth(c,k,z)+s*0.24 if k else z for c,k,z in W]; x=500-sum(ws)/2
        for (c,k,z),ww in zip(W,ws):
            if k: bg,fg=C[r.randrange(7)]; q=s*0.6; out+=g(shp(ragged(-ww/2+3,-q,ww-6,q*1.34,r.randrange(999),3.5,4),bg,3.5)+text(c,k,z,0,z*0.2,fg),f"translate({f(x+ww/2)} {f(y+r.uniform(-9,9))}) rotate({f(r.uniform(-9,9))})")
            x+=ww
    return out
def casefile():
    out=shp("M120 210C120 196 130 186 144 186H420L470 240H866C880 240 890 250 890 264V830H120Z","#b98a4c",9)+paper("M170 200L812 176L836 760L190 790Z","#f4ecda",6,3)+paper("M150 236L840 226L846 800L156 806Z","#efe3c6",6,5)+scribble(210,290,560,4,38,INK,5,4,0.55)
    out+=shp("M92 330C92 316 102 306 116 306H884C898 306 908 316 908 330L886 850C886 864 876 874 862 874H138C124 874 114 864 114 850Z","#d0a05c",10)+hat("M92 330L114 850C114 864 124 874 138 874H200L176 306H116C102 306 92 316 92 330Z",80,13,3.4,"#7a5523",0.8)+line("M150 336H850",4,"#f0cf95",0.8)
    out+=paper(rr(300,390,400,170,6),CREAM,6,6)+text("CASE No.","type",40,330,446,INK,anchor="start")+line("M520 448H674M330 494H674M330 536H674",3,INK,0.6)+text("221","hand",92,598,446,"#25406b")
    return out+g(line(rr(-230,-62,460,124,10),9,BLOOD,0.85)+line(rr(-214,-48,428,96,6),4,BLOOD,0.85)+text("CONFIDENTIAL","sans",72,0,26,BLOOD,0.04,extra='opacity="0.88"',maxw=396),"translate(520 712) rotate(-9)")
def stamp(a,b=None,col=BLOOD):
    def go():
        r=random.Random(len(a)); fs=min(190,190*860/twidth(a,"slab",190,0.02)); h=fs*1.5+(70 if b else 0); d=f"translate(500 500) rotate(-11)"
        body=line(rr(-468,-h/2,936,h,22),16,col)+line(rr(-444,-h/2+24,888,h-48,12),6,col)+text(a,"slab",fs,0,fs*0.36-(30 if b else 0),col,0.02,maxw=852)+(text(b,"type",50,0,h/2-46,col,0.12) if b else "")
        i=uid(); holes="".join(circle(r.uniform(-480,480),r.uniform(-h/2-10,h/2+10),r.uniform(2,8),"#000") for _ in range(230)); return f'<defs><mask id="{i}" maskUnits="userSpaceOnUse" x="-520" y="-400" width="1040" height="800"><rect x="-520" y="-400" width="1040" height="800" fill="#fff"/>{holes}</mask></defs><g transform="{d}"><g mask="url(#{i})">{body}</g></g>'
    return go
def evtag():
    b=paper("M-250 -170H330C344 -170 352 -160 352 -148V148C352 160 344 170 330 170H-250L-340 80V-80Z","#e2c07c",9,4)+f'<path fill-rule="evenodd" d="{ell(-270,0,40,40)}{ell(-270,0,18,18)}" fill="{BLOOD}" stroke="{INK}" stroke-width="6"/>'+text("EVIDENCE","slab",84,66,-72,INK,maxw=460)+line("M-180 -40H310M-180 30H310M-180 100H310",3.5,INK,0.6)
    b+="".join(text(s,"type",28,-176,y,INK,anchor="start") for s,y in(("ITEM",-6),("FOUND AT",64),("BY",134)))
    return g(b,"translate(560 580) rotate(30)")+line("M326 445C260 380 180 330 90 150M326 445C250 340 230 240 236 110",7,"#8a5a2c")
def evbag(): 
    gl,d=lin([(0,"#dfe9ea",0.55),(0.5,"#ffffff",0.25),(1,"#b9cacc",0.55)],0,0,1,1); return d+shp(rr(170,110,660,790,18),gl,8)+shp(rr(170,110,660,150,18),BLOOD,8)+text("EVIDENCE","slab",92,500,216,CREAM,0.04)+line("M180 300H820M180 312H820",4,STEEL_D)+g(key(),"translate(500 560) scale(0.5) translate(-500 -500)")+paper(rr(240,740,520,120,6),CREAM,5,5)+line("M260 780H740M260 820H740",3,INK,0.6)+line("M220 350L250 690M780 330L762 560",9,"#ffffff",0.85)
def key():
    u,d=lin([(0,BRASS_L,1),(0.5,BRASS,1),(1,BRASS_D,1)],0,0,0,1); q=f"{ell(200,500,110,110)}{ell(200,500,60,60)}"
    b="".join(f'<path fill-rule="evenodd" d="{ell(x,y,84,84)}{ell(x,y,44,44)}" fill="{u}" stroke="{INK}" stroke-width="8"/>' for x,y in((190,392),(190,608),(110,500)))
    return d+g(b+shp(rr(232,470,620,60,20),u,8)+shp("M250 440L300 430L316 500L300 570L250 560Z",u,8)+shp(rr(330,448,34,104,8),u,8)+shp("M690 530H842V680H800V640H776V680H734V650H690Z",u,8)+circle(204,500,40,u,1,f'stroke="{INK}" stroke-width="8"')+line("M380 486H820",6,"#fff3cf",0.8)+circle(204,500,12,INK),"translate(20 -30) rotate(-38 500 500)")
def handcuffs():
    k,d=lin([(0,STEEL_L,1),(0.5,STEEL,1),(1,STEEL_D,1)],0,0,1,1)
    def cuff(x,y,r): return g(f'<path fill-rule="evenodd" d="{ell(0,0,212,232)}{ell(0,0,158,178)}" fill="{k}" stroke="{INK}" stroke-width="9"/>'+hat("M0 232A212 232 0 0 0 212 0H158A158 178 0 0 1 0 178Z",45,12,3.4)+shp("M-70 -262H70L90 -170H-90Z",k,9)+circle(0,-222,15,INK)+rect(-5,-222,10,30,INK)+line("M-150 -150A200 222 0 0 0 -192 20",7,"#ffffff",0.8)+circle(150,-130,16,k,1,f'stroke="{INK}" stroke-width="7"'),f"translate({x} {y}) rotate({r})")
    chain="".join(f'<g transform="translate({x} {y}) rotate({a})"><path d="{rr(-46,-24,92,48,24)}" fill="none" stroke="{INK}" stroke-width="32"/><path d="{rr(-46,-24,92,48,24)}" fill="none" stroke="{STEEL}" stroke-width="16"/></g>' for x,y,a in((410,318,-14),(500,300,0),(590,318,14)))
    return d+chain+cuff(262,560,28)+cuff(738,560,-28)
def padlock():
    k,d=cyl(STEEL,STEEL_L,STEEL_D); u,d2=lin([(0,BRASS_L,1),(0.5,BRASS,1),(1,BRASS_D,1)],0,0,1,1); s="M320 480V340C320 120 680 120 680 340V480"
    return d+d2+line(s,96)+line(s,76,"#aab4ba")+line("M300 470V340C300 160 480 130 540 142",10,"#ffffff",0.8)+shp(rr(210,450,580,450,56),u,10)+hat("M700 456H734Q790 450 790 506V844Q790 900 734 900H266Q240 900 224 880C500 870 690 800 700 456Z",45,13,3.6)+circle(500,640,74,INK)+circle(500,630,34,"#000")+path("M484 640H516L532 760H468Z","#000")+line(ell(500,640,74,74),5,BRASS_L,0.6)+"".join(circle(x,y,14,BRASS_D,1,f'stroke="{INK}" stroke-width="5"') for x in(262,738) for y in(502,848))
def notebook():
    out=shp("M222 150H790C806 150 816 160 816 176V864C816 880 806 890 790 890H222Z","#7a2a20",9)+paper("M222 172H788V868H222Z",CREAM,5,8)+"".join(line(f"M250 {y}H770",2.5,"#6f8f9a",0.6) for y in range(260,850,46))+shp(rr(182,140,64,760,14),"#5a1b14",9)+"".join(line(f"M{170} {y}H262",10,STEEL_D)+line(f"M{172} {y-2}H260",4,STEEL_L) for y in range(186,880,52))
    out+=text("1. who lied?","hand",74,290,250,"#25406b",anchor="start")+text("2. mud: left boot only","hand",64,290,342,"#25406b",anchor="start")+text("3. why no bark?","hand",74,290,434,"#25406b",anchor="start")+line("M286 456C380 470 460 446 560 460",5,BLOOD)+line(ell(640,560,84,52),5,BLOOD)+text("9:40","hand",84,640,584,"#25406b")+scribble(290,660,380,3,46,"#25406b",3,4,0.7)
    return out+g(shp("M0 -14H340V14H0Z","#d9a441",6)+shp("M-60 0L0 -14V14Z","#ecd3a4",6)+path("M-60 0L-38 -5V5Z",INK)+shp("M340 -14H366V14H340Z",STEEL_L,6)+shp("M366 -14H392C400 -14 400 14 392 14H366Z","#c4574b",6)+line("M10 -4H336",3,"#8a5f1c",0.8),"translate(560 800) rotate(-48)")
def photo(kind=None):
    def go():
        out=shp("M170 110H830V890H170Z","#faf6ec",8)+rect(214,154,572,560,"#c9c2b0",0,1,f'stroke="{INK}" stroke-width="5"')
        u,d=lin([(0,"#8c8574",1),(1,"#3f3a33",1)]); out+=d+(clip(rr(217,157,566,554),kind()) if kind else rect(217,157,566,554,"#d9d3c3")+text("?","fell",380,500,570,"#9c9482"))
        return out+line("M260 780H740",3,INK,0.35)
    return go
def _alley():
    b=rect(200,150,600,570,"#b9b09b")+glow(500,330,330,"#fff6dd",0.9)+poly([(200,150),(420,150),(440,560),(200,720)],"#4d473d")+poly([(800,150),(590,150),(566,560),(800,720)],"#39342d")+poly([(200,720),(440,560),(566,560),(800,720)],"#8f8671")+"".join(rect(x,y,34,50,"#26221d") for x,y in((250,220),(330,220),(250,340),(330,340),(690,230),(690,350)))
    return b+g(shade_man("#1a1714"),"translate(506 640) scale(2.6)")+path("M506 640L380 720H560Z","#26221d",op=0.5)
def index_card(): return paper(rr(100,250,800,500,10),"#f7f0de",7,2)+line("M110 350H890",5,"#c4574b",0.9)+"".join(line(f"M110 {y}H890",2.6,"#6f8f9a",0.7) for y in(410,470,530,590,650,710))
def sticky(): u,d=lin([(0,"#f7dc74",1),(1,"#e6bf45",1)]); return d+shp("M160 160H840V760C780 800 730 830 700 850L160 840Z",u,6)+shp("M700 850C704 800 700 780 690 740C740 760 800 764 840 760C800 800 740 836 700 850Z","#c99f2c",6)
def scrap(): return paper("M120 300L240 270L300 296L420 262L520 290L640 250L760 284L880 262L896 420L868 520L890 640L850 742L700 720L600 752L470 724L380 760L250 730L150 752L132 610L108 480Z","#ead9b4",6,7)+hat("M120 300L132 610L150 752L250 730L380 760L470 724L600 752L700 720L850 742L890 640L840 700L700 690L600 716L470 690L380 726L250 700L176 716Z",30,11,3,"#8a6b3c",0.6)
def pin(col,dk,li):
    def go(): return line("M500 560L470 880",16)+line("M500 560L470 876",8,STEEL_L)+shp("M390 520C390 480 430 470 440 440L430 300C400 290 380 270 380 240C380 200 620 200 620 240C620 270 600 290 570 300L560 440C570 470 610 480 610 520C610 580 390 580 390 520Z",col,10)+hat("M570 300L560 440C570 470 610 480 610 520C610 560 540 570 500 566C540 500 540 380 530 300Z",60,11,3.6,dk,0.9)+line("M440 312L452 430",14,li,0.9)+shp(ell(500,238,118,34),li,9)
    return go
def string(): return line("M90 620C260 700 420 640 500 560S760 380 910 420",15,"#5a120e")+line("M90 618C260 698 420 638 500 558S760 378 910 418",9,"#c23a2e")+"".join(shp(ell(x,y,26,26),"#d9a441",7) for x,y in((90,618),(910,418)))
def tapestrip(): return shp("M10 432L990 402L992 566L12 598Z","#f0c22e",7)+clip("M10 432L990 402L992 566L12 598Z",g("".join(poly([(x,420),(x+44,420),(x+4,440),(x-40,440)],INK) for x in range(0,1040,88))+"".join(poly([(x,572),(x+44,572),(x+4,592),(x-40,592)],INK) for x in range(0,1040,88))+text("DO NOT CROSS","slab",92,500,540,INK,0.06),"rotate(-1.75 500 500)"))
# ================= laboratory, desk and street =================
def metal(h=False): return cyl(BRASS,BRASS_L,BRASS_D,not h)
def microscope():
    u,d=cyl(BRASS,BRASS_L,BRASS_D,False); k,d2=lin([(0,"#3a404b",1),(1,"#14161c",1)])
    out=d+d2+shp("M230 880C230 830 300 800 420 800H600C720 800 790 830 790 880Z",k,10)+shp("M650 810C760 700 780 520 690 400L640 440C700 540 690 660 590 760V810Z",k,10)+line("M690 470C730 580 710 680 650 770",7,"#8b96a1",0.6)
    out+=shp(rr(330,660,330,34,8),k,9)+shp(rr(400,640,120,18,4),"#cfe3e6",5)+circle(470,790,46,"#cfe3e6",1,f'stroke="{INK}" stroke-width="9"')+line("M446 800L490 766",6,"#ffffff")+line("M470 700V744",12)
    tube=shp(rr(-46,-330,92,52,8),"#22262f",8)+shp(rr(-36,-282,72,70,4),u,8)+shp(rr(-56,-214,112,300,10),u,9)+shp(rr(-44,84,88,60,6),u,8)+shp("M-32 144H32L22 200H-22Z",u,8)+line("M-56 -160H56M-56 40H56",4)+line("M-30 -200V70",6,"#fff3cf",0.8)
    return out+shp("M480 442L700 380L712 430L486 498Z",k,8)+circle(676,418,44,u,1,f'stroke="{INK}" stroke-width="9"')+circle(676,418,20,BRASS_D,1,f'stroke="{INK}" stroke-width="5"')+g(tube,"translate(468 424) rotate(0)")
def glass(d,liq=None,col="#6fae8c",w=8):
    """Glassware: contents clipped to the outline."""
    u,dd=lin([(0,"#e9f4f4",0.5),(0.5,"#ffffff",0.18),(1,"#a9c6ca",0.5)],0,0,1,0); return dd+path(d,u)+(clip(d,rect(0,liq,1000,1000,col,0,0.85)+line(f"M0 {liq}H1000",6,mix(col,"#ffffff",0.5),0.9)) if liq else "")+path(d,"none",INK,w)
def chemistry():
    k,d=lin([(0,"#3a404b",1),(1,"#14161c",1)]); u,d2=metal()
    out=d+d2+shp(rr(120,860,640,34,10),k,8)+shp(rr(150,180,24,690,6),k,7)+shp(rr(130,300,260,18,6),k,6)+line("M170 640H390",14)+line("M240 640H400",26)+line("M240 640H400",12,STEEL)
    out+=shp("M290 860C290 800 350 800 350 760V730H380V760C380 800 440 800 440 860Z",u,8)+shp("M364 726C330 700 344 664 366 628C390 664 404 700 366 726Z","#f0862e",5,"#b0421c")+shp("M366 720C352 704 358 684 367 668C378 684 382 704 366 720Z","#ffe08a",0)
    out+=glass("M340 210H396V400C470 430 500 500 490 556C480 620 420 640 368 640C316 640 256 620 246 556C236 500 266 430 340 400Z",520,"#4f9a72")+line("M330 210H406",12)+shp("M344 214L352 170H384L392 214Z","#a8743f",6)+"".join(circle(x,y,z,"#d6f2df",0.8) for x,y,z in((320,590,10),(360,560,14),(410,596,8),(390,540,7),(440,560,9)))+path("M272 520C276 480 300 450 330 436",stroke="#ffffff",w=10,op=0.8)
    out+=line("M368 190C372 100 560 90 600 190C620 260 640 300 640 420",26)+line("M368 190C372 100 560 90 600 190C620 260 640 300 640 420",14,"#dcebec")
    out+=glass("M600 420H680V560L780 800C790 836 770 860 740 860H540C510 860 490 836 500 800L600 560Z",730,"#8a3a5c")+line("M590 420H690",12)+path("M548 740L620 590",stroke="#ffffff",w=10,op=0.8)
    return out+"".join(glass(f"M{x} 610H{x+52}V830C{x+52} 868 {x} 868 {x} 830Z",y,c,7)+line(f"M{x-6} 610H{x+58}",9) for x,y,c in((800,700,"#d9a441"),(872,660,"#5d7fae")))+shp(rr(780,740,170,24,6),WOOD,7)+shp(rr(780,868,170,26,6),WOOD,7)
def poison():
    c,d=lin([(0,"#3f6fb0",1),(0.4,"#24487f",1),(1,"#122446",1)],0,0,1,0.3); b="M400 330V260H600V330C600 370 720 390 720 480V850C720 880 700 896 670 896H330C300 896 280 880 280 850V480C280 390 400 370 400 330Z"
    out=d+shp(b,c,10)+"".join(line(f"M{x} 470V880",5,"#0d1a35",0.8)+line(f"M{x+7} 470V880",3,"#8fb4e4",0.6) for x in(316,352,650,686))+shp(rr(386,232,228,46,12),c,9)+shp("M420 232L430 150C430 136 570 136 570 150L580 232Z","#b98a5a",9)+hat("M540 142C560 142 570 146 570 150L580 232H530Z",60,12,3.4)
    out+=paper(rr(372,480,256,330,6),"#efe3c6",7,4)+text("POISON","slab",56,500,540,BLOOD,maxw=222)+line("M392 562H608",3.5)
    sk=shp("M0 -70C52 -70 74 -36 70 4C68 28 50 34 46 44L40 66H-40L-46 44C-50 34 -68 28 -70 4C-74 -36 -52 -70 0 -70Z",CREAM,6)+path(ell(-28,2,17,19),INK)+path(ell(28,2,17,19),INK)+path("M0 20L-9 38H9Z",INK)+line("M-18 48V66M0 48V66M18 48V66",4)
    bone=line("M-96 34L96 100M96 34L-96 100",20)+line("M-96 34L96 100M96 34L-96 100",9,CREAM)+"".join(circle(x,y,11,CREAM,1,f'stroke="{INK}" stroke-width="5"') for x,y in((-100,26),(-92,44),(100,26),(92,44),(-100,108),(-92,90),(100,108),(92,90)))
    return out+g(bone+sk,"translate(500 660)")+text("NOT TO BE TAKEN","sans",27,500,794,INK)+path("M306 520V800",stroke="#d5e6ff",w=10,op=0.7)
def paperknife():
    k,d=lin([(0,"#f5f8f8",1),(0.5,STEEL,1),(0.52,"#6e7a84",1),(1,"#b8c3c8",1)],0,0,1,0); u,d2=metal()
    b=shp("M-34 -60C-38 -260 -24 -380 0 -470C24 -380 38 -260 34 -60Z",k,8)+line("M0 -440V-70",4,INK,0.6)+shp("M-120 -62C-140 -90 -108 -108 -96 -84C-60 -70 60 -70 96 -84C108 -108 140 -90 120 -62C90 -30 -90 -30 -120 -62Z",u,8)+shp("M-26 -40H26L32 60C36 150 30 190 24 220H-24C-30 190 -36 150 -32 60Z","#2c3f38",8)+"".join(line(f"M-31 {y}L31 {y+26}",5,BRASS) for y in(0,46,92,138))+shp("M-26 214H26V238H-26Z",u,7)+circle(0,272,40,u,1,f'stroke="{INK}" stroke-width="8"')+circle(0,272,20,BLOOD,1,f'stroke="{INK}" stroke-width="5"')+circle(-6,266,6,"#ffb3a6")
    return d+d2+g(b,"translate(560 580) rotate(38) scale(1.18)")
def candle(lit=True):
    u,d=metal(); w,d2=lin([(0,"#fffaf0",1),(1,"#d6c9a8",1)],0,0,1,0); out=d+d2
    if lit: out+=glow(480,250,240,"#ffd978",0.65)
    out+=f'<path d="{ell(790,770,90,74)}" fill="none" stroke="{INK}" stroke-width="42"/><path d="{ell(790,770,90,74)}" fill="none" stroke="{BRASS}" stroke-width="24"/>'+shp("M170 770C190 850 300 890 480 890C660 890 770 850 790 770Z",u,10)+shp(ell(480,770,312,56),u,9)+line(ell(480,766,262,40),4,BRASS_D)+shp(rr(400,680,160,90,8),u,9)
    out+=shp("M420 690V400C430 384 450 398 470 390C500 380 526 396 540 392V690Z",w,9)+shp("M420 400C400 440 404 520 414 556C426 560 432 540 430 500V420Z",w,7)+hat("M500 392C520 396 532 396 540 392V690H500Z",60,12,3.2,"#7a6a45",0.7)+line("M480 392V346",8)
    if lit: out+=shp("M480 366C430 340 440 270 482 190C520 270 530 340 480 366Z","#f6a23a",6,"#b0421c")+path("M480 360C456 340 462 296 481 250C500 296 506 340 480 360Z","#fff1b8")
    return out
def typewriter():
    k,d=lin([(0,"#39424e",1),(1,"#12151b",1)]); out=d+paper("M280 70H720V420H280Z",CREAM,8,4)+text("The facts are these.","type",40,310,150,INK,anchor="start",maxw=370)+"".join(line(f"M310 {y}H{x}",5,INK,0.5) for y,x in((200,680),(238,660),(276,690),(314,520)))
    out+=shp(rr(120,350,760,74,20),k,10)+line("M150 372H850",6,"#8b96a1",0.7)+circle(110,387,40,k,1,f'stroke="{INK}" stroke-width="9"')+circle(890,387,40,k,1,f'stroke="{INK}" stroke-width="9"')+line("M880 352L950 300",14)+circle(954,296,14,STEEL_L,1,f'stroke="{INK}" stroke-width="5"')
    out+=shp("M210 424H790L820 600H180Z",k,10)+shp("M360 440H640L660 520C600 560 400 560 340 520Z","#0b0d11",7)+"".join(line(f"M{500+i*8} 548L{500+i*26} 470",4,STEEL) for i in range(-5,6))+text("BAKER","fell",38,500,592,BRASS_L,0.2)+shp("M180 600H820L900 860C904 880 890 892 870 892H130C110 892 96 880 100 860Z",k,10)
    for r_,(n,y) in enumerate(((10,650),(10,708),(9,766),(8,822))):
        x0=500-(n-1)*(33+r_*1.6)
        for i in range(n): x=x0+i*(66+r_*3.2); out+=circle(x,y+5,24,"#000",0.6)+circle(x,y,23,CREAM,1,f'stroke="{STEEL}" stroke-width="6"')+circle(x,y,26,"none",1,f'stroke="{INK}" stroke-width="3"')+text(["QWERTYUIOP","ASDFGHJKL;","ZXCVBNM,.","  SPACE  "][r_][i] if r_<3 else "?!&-/123"[i],"type",24,x,y+9,INK)
    return out+shp(rr(330,856,340,22,10),CREAM,5)
def desklamp(lit=True):
    u,d=metal(); e,d2=lin([(0,"#3f8f63",1),(0.6,"#1f5f40",1),(1,"#0f3a27",1)]); b,d3=lin([(0,"#ffe9a8",0.7),(1,"#ffe9a8",0)]); out=d+d2+d3
    if lit: out+=path("M190 420L70 900H930L810 420Z",b)
    return out+shp("M320 890C320 850 400 836 500 836C600 836 680 850 680 890Z",u,9)+shp(rr(480,420,40,420,6),u,8)+circle(500,640,34,u,1,f'stroke="{INK}" stroke-width="8"')+(path(ell(500,420,230,26),"#fff1b8") if lit else "")+shp("M260 230C160 260 130 360 140 420H860C870 360 840 260 740 230C640 206 360 206 260 230Z",e,10)+hat("M740 230C840 260 870 360 860 420H760C770 350 740 270 660 218C690 220 720 224 740 230Z",60,13,3.6)+line("M210 340C230 290 260 270 300 258",13,"#b8e6c9",0.7)+line("M150 402H850",5,"#0b2d1e")+shp("M480 214L488 170H512L520 214Z",u,7)+line("M560 440V560",5)+circle(560,572,13,u,1,f'stroke="{INK}" stroke-width="5"')
def telephone():
    k,d=cyl("#2c313b","#7c8794","#0f1116",False); u,d2=metal(); out=d+d2+shp("M290 900C290 850 380 836 500 836C620 836 710 850 710 900Z",k,10)+shp("M440 842L468 380H532L560 842Z",k,10)+shp(rr(430,360,140,40,10),u,8)
    out+=line("M480 330L560 290",26)+shp("M430 200C390 260 400 330 440 380C520 380 610 330 640 250C600 200 500 170 430 200Z","#1b1e26",9)+shp(ell(530,250,120,64).replace("Z","Z"),"#2c313b",0,"none")+shp("M640 250C700 220 730 160 740 110C770 130 830 260 800 360C760 350 690 330 640 320Z",k,9)+g(shp(ell(0,0,34,130),"#0d0f14",8),"translate(772 236) rotate(-14)")
    out+=line("M430 480H330",20)+line("M430 480H330",8,STEEL)+shp("M250 420C230 420 220 440 226 470L250 690C250 740 330 740 330 690L344 470C350 440 340 420 320 420Z",k,9)+shp("M210 690H372L390 760C390 784 192 784 192 760Z",k,9)+line("M280 420C270 330 200 300 150 380C100 480 120 800 180 860C230 900 290 880 320 876",11)+line("M470 440L452 800",7,"#aab4be",0.7)
    return out
def coffee():
    m,d=lin([(0,"#fffaf0",1),(1,"#cdbfa4",1)],0,0,1,0.4); return d+shp("M120 800C120 860 300 890 470 890C640 890 820 860 820 800Z",m,9)+shp(ell(470,800,350,48),m,9)+f'<path d="M690 520C820 500 850 700 660 720" fill="none" stroke="{INK}" stroke-width="54" stroke-linecap="round"/><path d="M690 520C820 500 850 700 660 720" fill="none" stroke="#efe6d2" stroke-width="36" stroke-linecap="round"/>'+shp("M220 470C224 650 280 800 380 812H560C660 800 716 650 720 470Z",m,10)+shp(ell(470,470,250,54),"#e6dac0",9)+path(ell(470,478,218,40),"#3a2015")+path("M300 478A170 28 0 0 1 420 452",stroke="#9a6a42",w=8,op=0.9)+hat("M720 470C716 650 660 800 560 812H500C600 780 650 650 660 505Z",60,13,3.4,"#7a6a45",0.7)+"".join(line(f"M{x} 400C{x-40} 340 {x+40} 290 {x} 220C{x-30} 170 {x+20} 140 {x+6} 100",15,"#ffffff",0.6)+line(f"M{x} 400C{x-40} 340 {x+40} 290 {x} 220C{x-30} 170 {x+20} 140 {x+6} 100",4,FOG,0.8) for x in(390,480,570))
def camera():
    k,d=lin([(0,"#434b57",1),(1,"#171a21",1)]); m,d2=lin([(0,STEEL_L,1),(1,STEEL,1)]); l,d3=rad([(0,"#9ad0e0",1),(0.4,"#2f5f7c",1),(1,"#0b1622",1)],0.36,0.34,0.8)
    fl=shp("M640 60C560 60 520 120 520 190C520 260 560 320 640 320C720 320 760 260 760 190C760 120 720 60 640 60Z",m,9)+line(ell(640,190,84,92),4,STEEL_D)+line(ell(640,190,54,60),4,STEEL_D)+circle(640,190,26,"#fff6d2",1,f'stroke="{INK}" stroke-width="6"')+shp(rr(618,300,44,200,6),m,8)
    return d+d2+d3+fl+shp(rr(120,400,760,460,34),k,10)+shp("M300 400L340 330H520L560 400Z",k,9)+shp(rr(380,350,100,40,6),"#9ad0e0",6)+shp(rr(120,480,760,20,0),m,6)+circle(470,650,196,m,1,f'stroke="{INK}" stroke-width="10"')+circle(470,650,160,"#1b1e26",1,f'stroke="{INK}" stroke-width="6"')+circle(470,650,116,l,1,f'stroke="{INK}" stroke-width="7"')+path("M404 610A80 80 0 0 1 450 574",stroke="#ffffff",w=16,op=0.9)+circle(780,580,34,m,1,f'stroke="{INK}" stroke-width="7"')+shp(rr(180,370,90,34,8),m,7)+text("DAILY LAMP","sans",32,776,800,BRASS_L,maxw=150)+shp(rr(160,540,90,280,8),"#262a33",5)+hat(rr(160,540,90,280,8),45,12,2.4,STEEL,0.4)
def doctorbag():
    b,d=lin([(0,"#7a4a2a",1),(0.6,"#4d2b16",1),(1,"#2c170b",1)],0,0,0.6,1); u,d2=metal(); return d+d2+line("M360 330C360 180 640 180 640 330",42)+line("M360 330C360 180 640 180 640 330",22,"#6a3c20")+shp("M210 370C240 330 760 330 790 370L880 760C900 850 860 880 800 880H200C140 880 100 850 120 760Z",b,10)+shp(rr(200,346,600,46,20),u,9)+hat("M790 370L880 760C900 850 860 880 800 880H640C760 820 780 600 740 392Z",60,13,3.8)+shp(rr(450,340,100,90,10),u,8)+circle(500,392,14,INK)+line("M250 430C220 540 190 700 180 800",11,"#b98455",0.7)+line("M150 800C400 840 600 840 850 800",4,"#1a0d06",0.6)+text("J. H. W.","fell",62,500,660,BRASS_L,0.05)
def knight():
    m,d=lin([(0,"#4a4f5c",1),(1,"#15171d",1)],0,0,1,0.6); u,d2=metal(); return d+d2+shp("M250 900C250 850 290 830 330 830H670C710 830 750 850 750 900Z",m,10)+shp("M330 830C340 780 350 760 370 740H630C650 760 660 780 670 830Z",m,9)+shp("M372 740C360 600 470 560 470 460C400 500 350 520 300 520C260 520 236 480 250 450C300 380 340 300 372 240C380 200 370 160 380 130C420 150 440 170 450 190C600 180 720 300 710 500C706 600 640 660 632 740Z",m,10)+hat("M450 190C600 180 720 300 710 500C706 600 640 660 632 740H560C600 600 640 520 610 400C590 300 530 230 450 190Z",60,13,3.8,"#000",0.7)+circle(410,300,15,GAS)+line("M286 466L306 480",7,"#8d95a8")+line("M480 220C590 230 650 330 640 460M520 210C620 240 680 340 670 470",6,"#8d95a8",0.6)+shp(rr(340,732,320,22,8),u,6)
def gem():
    c="#3f86d6"; P=[(250,400),(360,260),(640,260),(750,400),(500,800)]; T=[(360,260),(430,400),(500,260),(570,400),(640,260)]; out=glow(500,480,430,"#8fc6ff",0.55)+poly(P,c)
    F=[((250,400),(360,260),(430,400),"#6fb0f0"),((360,260),(500,260),(430,400),"#a9d6ff"),((430,400),(500,260),(570,400),"#cfeaff"),((500,260),(640,260),(570,400),"#7fbaf2"),((570,400),(640,260),(750,400),"#4a92dd"),((250,400),(430,400),(500,800),"#2f6fbd"),((430,400),(570,400),(500,800),"#5a9fe6"),((570,400),(750,400),(500,800),"#1f5599")]
    out+="".join(poly([a,b,q],k,1,f'stroke="{INK}" stroke-width="4" stroke-linejoin="round"') for a,b,q,k in F)+path("M250 400L360 260H640L750 400L500 800Z","none",INK,10)
    return out+"".join(path(f"M{x} {y-s}Q{x} {y} {x+s} {y}Q{x} {y} {x} {y+s}Q{x} {y} {x-s} {y}Q{x} {y} {x} {y-s}Z","#ffffff") for x,y,s in((330,250,64),(720,330,40),(560,660,34)))
def goose():
    w,d=lin([(0,"#ffffff",1),(1,"#d5d2c4",1)]); body="M300 880C180 850 130 740 170 640C120 640 90 610 80 570C160 590 230 560 290 520C360 470 430 470 500 500C560 520 590 480 580 420C570 340 560 270 590 210C620 150 700 130 750 170C790 200 790 250 770 280C740 320 710 330 712 380C716 480 760 560 740 680C716 820 560 890 440 890Z"
    return d+line("M400 880V950M400 950l-46 16M400 950l46 16M400 950V972",12,"#d9822e")+line("M530 860V950M530 950l-46 16M530 950l46 16",12,"#d9822e")+shp(body,w,10)+shp("M768 206L892 240C896 262 880 276 860 276L772 270Z","#e88a2e",8)+line("M776 240L870 256",4)+circle(716,208,13,INK)+circle(720,204,4,"#fff")+shp("M250 640C330 560 480 570 560 640C540 740 440 800 330 790C280 770 250 710 250 640Z",w,8)+line("M330 790C420 760 480 720 520 660M296 740C380 720 430 690 470 640",6)+hat("M740 680C716 820 560 890 440 890H300C440 860 600 800 650 640C690 580 690 460 690 420C716 500 760 560 740 680Z",50,13,3.4,INK,0.5)+shp("M596 330C640 350 690 344 726 322L728 350C690 372 640 378 592 360Z",BLOOD,6)
def snake():
    r=lambda w,c,o=1:line("M500 60C540 160 440 240 500 340C560 440 440 520 500 620",w,c,o); s="M560 190C420 200 390 270 500 300C640 330 640 400 500 420C360 440 360 520 500 540C640 560 660 640 560 690C480 730 420 700 400 660"
    u,d=tile(46,46,rect(0,0,46,46,"#c9a24b")+circle(12,14,9,"#4a3416")+circle(35,36,9,"#4a3416")+circle(34,10,4,"#6a4d22")+circle(11,37,4,"#6a4d22"))
    out=d+line("M500 40V760",34)+line("M500 40V760",20,"#8a2a22")+"".join(line(f"M490 {y}L510 {y+16}",4,"#d9a441") for y in range(56,750,30))+shp("M462 750H538L556 900H444Z","#8a2a22",8)+"".join(line(f"M{x} 780L{x-6+(x-500)//8} 896",4,"#d9a441") for x in(470,485,500,515,530))+shp(rr(456,736,88,30,10),BRASS,7)
    out+=f'<path d="{s}" fill="none" stroke="{INK}" stroke-width="66" stroke-linecap="round"/><path d="{s}" fill="none" stroke="{u}" stroke-width="48" stroke-linecap="round"/>'
    out+=clip(rr(470,262,60,70)+rr(470,470,60,96),line("M500 40V760",34)+line("M500 40V760",20,"#8a2a22")+"".join(line(f"M490 {y}L510 {y+16}",4,"#d9a441") for y in range(56,750,30)))
    return out+shp("M372 640C330 620 270 640 240 690C250 730 330 740 384 716C420 700 420 660 372 640Z",u,8)+circle(300,676,11,INK)+circle(303,673,3.6,"#fff")+line("M244 696L190 712L166 700M190 712L172 734",7,BLOOD)+circle(566,190,24,u,1,f'stroke="{INK}" stroke-width="8"')
def pips():
    out=envelope(False); r=random.Random(3)
    return g(out,"translate(0 -130)")+"".join(g(shp("M0 -52C34 -30 36 26 0 46C-36 26 -34 -30 0 -52Z","#f0d59a",7)+line("M-4 -34C8 -10 8 14 0 34",4,"#a8762c")+hat("M0 -52C34 -30 36 26 0 46C14 10 14 -20 0 -52Z",60,9,2.6,"#a8762c",0.8),f"translate({x} {y}) rotate({a}) scale(1.7)") for x,y,a in((210,770,40),(360,880,-30),(520,790,80),(680,890,15),(810,780,-60)))
def slipper():
    c,d=lin([(0,"#b23a30",1),(0.6,"#8a241c",1),(1,"#55110d",1)]); body="M470 420C560 380 760 360 850 380C900 440 900 560 880 640C870 690 840 700 800 700L300 720C150 726 70 640 66 520C62 400 130 330 206 350C240 360 250 400 226 420C196 410 160 440 170 500C180 550 240 540 300 510C360 480 410 450 470 420Z"
    tob="".join(line(f"M{x} 420C{x+a*0.3:.0f} {400-b*0.4:.0f} {x+a:.0f} {400-b*0.6:.0f} {x+a*0.6:.0f} {400-b}",9,k)+line(f"M{x} 420C{x+a*0.3:.0f} {400-b*0.4:.0f} {x+a:.0f} {400-b*0.6:.0f} {x+a*0.6:.0f} {400-b}",3,"#e0b070",0.7) for x,a,b,k in((540,-50,70,"#7a4a22"),(580,-20,110,"#a8743f"),(620,30,96,"#5d3417"),(650,-26,130,"#a8743f"),(690,40,110,"#7a4a22"),(730,10,140,"#8a5a2c"),(770,50,90,"#a8743f"),(800,-10,80,"#5d3417")))
    out=d+shp("M480 416C560 340 780 320 856 384C800 440 580 460 480 416Z","#3a0d0a",8)+tob+shp(body,c,10)+line("M478 424C580 462 780 450 852 388",13,BRASS)+line("M190 690C360 660 640 660 876 640",7,BRASS)+hat("M850 380C900 440 900 560 880 640C870 690 840 700 800 700L300 720C420 700 780 660 850 380Z",50,13,3.8)
    return out+"".join(g(path("M0 -30Q6 -6 30 0Q6 6 0 30Q-6 6 -30 0Q-6 -6 0 -30Z",BRASS_L,INK,3),f"translate({x} {y})") for x,y in((400,600),(520,560),(650,580),(300,620)))+circle(216,372,26,BRASS,1,f'stroke="{INK}" stroke-width="7"')
def door(num="221B"):
    k,d=lin([(0,"#2d3a35",1),(1,"#16201c",1)]); u,d2=metal(); s,d3=lin([(0,"#e6dcc6",1),(1,"#b7aa8c",1)]); g_,d4=lin([(0,"#ffe08a",1),(1,"#e9a63c",1)])
    out=d+d2+d3+d4+shp("M240 910V300C240 150 380 60 500 60C620 60 760 150 760 300V910Z",s,10)+"".join(line(f"M240 {y}H300M700 {y}H760",5,INK,0.5) for y in range(360,900,90))+shp("M300 300C300 190 400 120 500 120C600 120 700 190 700 300Z",g_,9)+"".join(line(f"M500 300L{f(500+200*math.cos(math.radians(a)))} {f(300-180*math.sin(math.radians(a)))}",7) for a in(28,60,90,120,152))+shp(ell(500,300,60,50),g_,7)+rect(290,300,420,20,INK)+shp(rr(306,318,388,592,4),k,9)
    out+="".join(shp(rr(x,y,136,h,4),"#22302a",7)+line(f"M{x+10} {y+h-10}V{y+10}H{x+126}",5,"#6f8a7e",0.6) for x in(340,524) for y,h in((360,60),(520,170),(720,160)))
    return out+text(num,"fat",74,500,496,BRASS_L)+circle(500,600,34,u,1,f'stroke="{INK}" stroke-width="7"')+f'<path d="{ell(500,628,30,34)}" fill="none" stroke="{INK}" stroke-width="20"/><path d="{ell(500,628,30,34)}" fill="none" stroke="{BRASS}" stroke-width="10"/>'+circle(668,640,18,u,1,f'stroke="{INK}" stroke-width="6"')+shp(rr(440,694,120,22,4),u,6)+shp("M200 910H800V950H200Z",s,9)
def streetsign(a="BAKER STREET",b="W."): return shp(rr(60,340,880,320,10),"#1b1d24",9)+rect(84,364,832,272,"#f4f0e4",4)+rect(100,380,800,240,"none",0,1,f'stroke="{INK}" stroke-width="5"')+text(a,"sans",150,440 if b else 500,555,INK,0.02,maxw=640 if b else 760)+(text(b,"sans",120,838,555,"#b3261c") if b else "")+"".join(circle(x,y,10,STEEL,1,f'stroke="{INK}" stroke-width="4"') for x in(76,924) for y in(356,644))
def gaslamp(lit=True):
    k,d=cyl("#2a313a","#7c8794","#0f1217",False); y_,d2=lin([(0,"#fff3c4",1),(1,"#f0a63c",1)]); out=d+d2+(glow(500,250,330,"#ffd978",0.7) if lit else "")
    out+=shp("M380 960L400 900H600L620 960Z",k,8)+shp("M430 900L450 760H550L570 900Z",k,8)+shp(rr(474,430,52,340,4),k,8)+shp(rr(456,740,88,26,8),k,7)+shp(rr(450,560,100,22,8),k,7)+line("M330 470H670",22)+line("M330 468H670",8,"#7c8794")+circle(326,470,14,k,1,f'stroke="{INK}" stroke-width="6"')+circle(674,470,14,k,1,f'stroke="{INK}" stroke-width="6"')
    return out+shp("M440 400H560L540 440H460Z",k,8)+shp("M430 396L380 190H620L570 396Z",y_ if lit else "#8fa3a6",9)+line("M500 190V396M462 396L436 190M538 396L564 190",6)+(shp("M500 350C476 334 482 296 500 264C518 296 524 334 500 350Z","#ffffff",0,"none") if lit else "")+shp("M360 190L430 110H570L640 190Z",k,9)+shp("M466 110L480 70H520L534 110Z",k,8)+circle(500,58,14,k,1,f'stroke="{INK}" stroke-width="6"')
def matchbox():
    out=shp("M170 520L640 400L840 500L360 640Z","#e3b23f",9)+shp("M170 520V640L360 770V640Z","#7a4a22",9)+shp("M360 640L840 500V620L360 770Z",BLOOD,9)+hat("M360 640L840 500V620L360 770Z",-16,12,3,"#3a0d0a",0.5)+g(text("LUCIFERS","slab",70,0,0,INK),"matrix(0.95 -0.25 0.75 0.42 500 528)")
    return out+g(shp("M0 -12H380V12H0Z","#e8cd97",7)+shp("M-60 0C-58 -34 -10 -34 6 -14V14C-10 34 -58 34 -60 0Z",BLOOD,7)+line("M20 -4H360",3,"#a8762c"),"translate(300 330) rotate(-14)")
# ================= people =================
def tie(P,k=1.0): return smooth(P,True,k)
def hair(col): return shp("M306 420H524C522 480 514 540 508 606L486 628C480 570 470 520 440 506C424 560 410 640 374 706C330 706 302 640 300 570C298 500 300 450 306 420Z",col,7)
def face(skin=SKIN,dk=SKIN_D,brow=0,nose=0,tip=0,lip=0,chin=0,jaw=0,neck=0,hatch=True):
    """Profile to the right. The numbers push single features out (+) or in (-)."""
    P=[(640,330),(668,400),(678+brow,440),(686+brow,458),(672,486),(700+nose*0.5,528),(738+nose,572+tip),(742+nose,590+tip),(716+nose*0.5,602),(690,606),(696+lip,632),(686,644),(694+lip,662),(678,682),(690+chin,712),(686+chin,744),(652+chin*0.7,768+jaw*0.3),(590,764+jaw*0.6),(520,732+jaw),(490+neck,780),(496+neck,806),(320,806),(330,700),(330,420),(440,300)]
    out=shp(tie(P,0.9),skin,8)
    if hatch: out+=clip(tie(P,0.9),hat("M300 420V880H500C486 820 500 770 520 740L560 790H700V734C640 748 560 720 520 640C500 600 470 560 470 420Z",40,12,3.2,dk,0.8))+path(tie(P,0.9),"none",INK,8)
    return out
def eye(x=634,y=492,k=1,col=INK): return line(f"M{x-34} {y+4}C{x-14} {y-16} {x+8} {y-16} {x+26} {y-2}",7,col)+path(ell(x+4,y+2,8*k,10*k),col)+line(f"M{x-20} {y+18}C{x-4} {y+22} {x+10} {y+18} {x+18} {y+12}",3.5,col,0.6)
def brow(d,w=13,col="#33241a"): return line(d,w,col)
def ear(x=478,y=530,sk=SKIN): return shp(f"M{x+20} {y-44}C{x-20} {y-70} {x-50} {y-30} {x-34} {y+10}C{x-26} {y+40} {x-10} {y+58} {x+8} {y+46}C{x+20} {y+30} {x+24} {y} {x+20} {y-44}Z",sk,7)+line(f"M{x+6} {y-30}C{x-20} {y-34} {x-26} {y-4} {x-8} {y+18}",4,SKIN_D)
def holmes(pipe=True,hatless=False):
    t,d=tweed("#8f8468","#5e553f","#8c2f22",44,8); t2,d2=tweed(s=44,ang=-6); out=d+d2
    out+=shp("M60 1000C70 860 170 760 330 720L560 740C740 760 850 860 880 1000Z",t,10)+hat("M60 1000C70 860 170 760 330 720C250 800 210 900 220 1000Z",60,13,3.6)
    out+=face(nose=20,tip=4,chin=10,brow=6)+shp("M300 690C360 760 460 800 566 806L584 880C460 880 330 840 270 770Z",CREAM,8)+shp("M520 800L600 792L650 900L560 930Z",BLOOD,8)+hat("M560 830L650 900L560 930Z",30,10,3)
    out+=shp("M250 730C330 800 440 860 560 880L540 1000H200C180 900 200 800 250 730Z",t,10)+line("M560 880L540 1000",6)+circle(590,950,16,WOOD_D,1,f'stroke="{INK}" stroke-width="5"')
    out+=hair("#2a211d")+ear()+eye()+brow("M606 466C630 448 660 448 684 462")+line("M640 650C660 648 676 646 690 645",6)+line("M600 560C616 590 612 620 598 640",4.5,SKIN_D)+line("M700 590C690 584 680 588 678 598",4.5,INK,0.8)
    out+=shp("M336 420C250 460 190 520 176 580C172 604 190 612 208 602C260 560 330 540 420 520L420 440Z",t2,9)+hat("M176 580C172 604 190 612 208 602C260 560 330 540 420 520L416 496C330 510 250 540 176 580Z",20,12,3.4)
    out+=shp("M304 474C280 300 370 170 510 170C640 170 716 280 706 420C600 400 420 420 304 474Z",t2,10)+hat("M304 474C280 300 370 170 510 170C400 210 350 330 380 446Z",60,12,3.6)
    out+=shp("M640 396C730 392 850 420 884 456C894 472 880 484 862 480C790 462 710 462 640 446Z",t2,9)+hat("M884 456C894 472 880 484 862 480C790 462 710 462 640 446V430C730 440 820 448 884 456Z",10,11,3.4)
    out+=shp("M404 494C390 380 420 260 506 184C580 260 610 360 606 440C550 470 470 490 404 494Z",t2,9)+hat("M506 184C580 260 610 360 606 440L566 456C570 360 550 260 506 184Z",-60,12,3.4)
    out+=shp("M504 176C470 130 410 130 404 158C404 184 460 196 504 182Z",BLOOD,7)+shp("M510 176C548 128 604 132 608 160C606 186 552 194 510 182Z",BLOOD,7)+circle(507,178,16,"#6f1812",1,f'stroke="{INK}" stroke-width="6"')
    return out+(g(calabash(),"translate(646 500) scale(0.36)") if pipe else "")
def cameo(body,seed=1): return shp(ell(500,500,400,470),"#5d7476",10)+line(ell(500,500,376,446),6,CREAM,0.8)+clip(ell(500,500,366,436),body)
def silhouette_holmes(col=INK):
    P="M306 476C282 300 372 172 508 172C640 172 704 270 706 392C770 396 850 420 884 456C894 472 880 484 862 480C800 464 740 460 690 456L676 486L710 530C730 556 758 570 762 580C764 596 740 604 716 604L692 608L698 632L688 644L696 662L682 682L700 712C700 744 684 764 652 770C610 776 560 760 526 744C500 800 540 830 580 850C760 866 850 900 880 1000H60C70 860 170 760 320 720C300 660 296 600 300 560C260 570 230 588 208 602C190 612 172 604 176 580C190 530 240 490 306 476Z"
    return path(P,col)+path("M506 190C466 120 400 128 404 158C404 184 460 196 506 190C552 194 606 186 608 160C604 128 546 120 506 190Z",col)+g(f'<g fill="{col}">'+path("M676 330C690 520 640 668 536 688C462 700 384 660 322 566C260 470 210 370 128 330C100 324 76 356 104 384C190 430 226 520 268 604C350 742 456 822 590 812C800 796 908 560 912 330C960 300 940 226 794 226C650 226 630 300 676 330Z",col)+'</g>',"translate(646 500) scale(0.36)")
def watson():
    w,d=lin([(0,"#6b5a4a",1),(1,"#3a2f27",1)]); out=d+shp("M60 1000C80 850 200 770 340 740L560 750C740 780 860 870 890 1000Z",w,10)+hat("M60 1000C80 850 200 770 340 740C270 820 240 900 240 1000Z",60,13,3.6)
    out+=face("#e6bd97","#a8764e",nose=-10,lip=-6,chin=-6,jaw=22,brow=-2)+shp("M310 730C380 790 480 818 584 820L590 880C470 890 350 860 290 800Z",CREAM,8)+shp("M548 836L640 830L620 880L660 1000H520L560 890Z","#2f4a52",8)+shp("M270 760C340 830 440 880 540 890L520 1000H200C190 900 210 820 270 760Z",w,10)+hat("M270 760C340 830 440 880 540 890L536 920C420 900 330 860 262 790Z",20,12,3.4)
    out+=hair("#6b4226")+ear(sk="#e6bd97")+eye()+brow("M604 470C630 456 660 456 682 468",15,"#5a3620")+line("M598 520C590 512 584 504 586 494",3.5,"#a8764e")
    out+=shp("M700 604C680 600 650 604 626 626C606 644 584 652 566 644C580 676 620 690 660 676C690 670 716 660 724 640C722 622 712 608 700 604Z","#7a4a28",7)+"".join(line(f"M{690-i*20} {616+i*4}C{680-i*20} {634+i*4} {672-i*22} {650+i*3} {654-i*22} {664-i*2}",3,INK,0.6) for i in range(4))
    return out+g(bowler(),"translate(-2 -98) rotate(-3 500 500) scale(0.98 0.76)")
def constable():
    c,d=lin([(0,"#2c3a56",1),(1,"#161f33",1)]); u,d2=metal(); out=d+d2+shp("M60 1000C80 850 200 770 340 740L560 750C740 780 860 870 890 1000Z",c,10)+hat("M60 1000C80 850 200 770 340 740C270 820 240 900 240 1000Z",60,13,3.6)+face("#e2b48c","#a06a44",nose=6,chin=-4,jaw=16)+shp("M300 720C380 790 490 822 596 820L604 890C470 900 340 860 270 790Z",c,9)+text("221","sans",44,470,862,STEEL_L)+"".join(circle(x,y,15,u,1,f'stroke="{INK}" stroke-width="5"') for x,y in((640,930),(652,984)))
    out+=hair("#4a2f1e")+ear(sk="#e2b48c")+eye()+brow("M602 468C630 450 660 450 684 464",17,"#3a2416")
    out+=shp("M704 600C680 596 640 604 610 640C590 664 560 672 540 656C552 700 610 712 656 690C690 680 724 668 728 640C726 616 716 604 704 600Z","#4a2f1e",7)+line("M420 470C440 600 520 720 640 776",15)+line("M420 470C440 600 520 720 640 776",6,"#4a3626")
    h="M300 470C290 260 380 70 510 60C640 60 720 240 716 440C600 420 420 430 300 470Z"; out+=shp("M280 476C420 420 620 410 726 436C790 444 830 470 836 492C834 508 810 506 780 498C640 466 420 470 230 540C210 544 204 524 216 510C234 494 256 484 280 476Z",c,9)+shp(h,c,10)+hat("M300 470C290 260 380 70 510 60C420 140 380 280 400 440Z",60,12,3.6,"#000",0.7)+line("M306 410C430 366 600 360 712 382",16)+line("M306 410C430 366 600 360 712 382",6,"#59657c")+circle(512,54,20,u,1,f'stroke="{INK}" stroke-width="6"')
    star="".join(f"{'M' if i==0 else 'L'}{f(600+(66 if i%2==0 else 34)*math.sin(i*TAU/16))} {f(270-(66 if i%2==0 else 34)*math.cos(i*TAU/16))}" for i in range(16))+"Z"; return out+shp(star,STEEL_L,6)+circle(600,270,22,c,1,f'stroke="{INK}" stroke-width="5"')+line("M430 160C400 230 390 290 392 350",10,"#59657c",0.7)
def adventuress():
    c,d=lin([(0,"#7c2f45",1),(1,"#43142a",1)]); v,d2=lin([(0,"#2b2030",1),(1,"#120d16",1)]); out=d+d2+shp("M120 1000C140 880 250 810 360 780L540 790C690 810 800 890 820 1000Z",c,10)+hat("M120 1000C140 880 250 810 360 780C300 850 280 920 290 1000Z",60,13,3.4)
    out+=face("#f0d2b4","#c08f6c",nose=-14,tip=-6,lip=6,chin=-8,brow=-8,jaw=-4,neck=-30)+shp("M330 740C390 790 450 800 510 780L530 880C450 910 370 900 310 860Z","#f3e6e0",8)+"".join(line(f"M{340+i*34} {764+i*5}L{346+i*32} {876+i*3}",4,"#b08f9c",0.8) for i in range(5))+shp(ell(520,862,28,34),"#3f7a68",6)
    out+=shp("M640 340C560 300 400 300 320 380C230 470 220 620 300 690C350 720 400 700 410 650C400 600 430 560 476 560C500 520 520 470 600 440C640 430 660 400 640 340Z","#5a2c1a",9)+"".join(line(dd,4.5,"#b0693c",0.8) for dd in("M330 420C280 500 270 590 320 660","M380 390C320 480 320 580 366 670","M600 360C520 360 440 400 390 480","M620 400C550 400 490 440 450 520"))+shp("M480 560C470 580 476 606 490 610C504 606 506 580 496 560Z","#f0d2b4",5)+circle(492,624,10,BRASS_L,1,f'stroke="{INK}" stroke-width="4"')+eye(632,494,0.95)+line("M656 488l22 -12M650 480l14 -14",5)+brow("M602 462C626 446 656 446 676 458",8,"#4a2415")+shp("M702 626C690 622 676 630 666 644C676 660 690 668 700 664C700 654 696 648 690 644C698 640 702 634 702 626Z","#b0322c",5)
    out+=shp("M210 400C260 300 420 230 590 236C720 240 820 290 850 340C858 362 840 372 816 366C660 330 440 340 290 430C250 452 200 440 210 400Z",v,10)+shp("M330 320C340 200 440 150 540 156C640 164 690 220 680 280C560 250 430 260 330 320Z",v,9)+shp("M330 330C430 262 560 250 684 282L686 312C560 280 440 296 336 362Z","#7c2f45",7)
    out+=shp("M380 290C260 260 150 150 170 60C260 60 380 130 440 240C450 280 420 300 380 290Z","#d9a441",9)+line("M190 78C260 130 340 200 410 276",6)+"".join(line(f"M{210+i*32} {96+i*28}L{250+i*30} {76+i*26}M{210+i*32} {96+i*28}L{196+i*34} {134+i*26}",4,INK,0.6) for i in range(6))+shp("M430 200C340 130 330 40 380 10C450 40 490 120 480 210Z","#b0322c",8)+line("M388 26C410 90 440 150 462 206",5)
    net="".join(line(f"M{430+i*46} 330L{560+i*46} 640M{430+i*46+150} 320L{430+i*46} 640",2.4,INK,0.5) for i in range(-3,8)); return out+clip("M470 330C600 316 740 330 800 356C800 470 770 580 700 616C600 600 520 540 470 440Z",net)
def noir():
    c,d=lin([(0,"#a08a68",1),(1,"#594a35",1)]); out=d+shp("M40 1000C60 850 190 780 330 750L570 760C750 790 870 870 900 1000Z",c,10)+hat("M40 1000C60 850 190 780 330 750C260 820 220 910 230 1000Z",60,13,3.8)+face("#d9b48c","#7a5232",nose=4,chin=14,jaw=24,brow=8)
    out+=clip("M330 420H760V700H330Z",path("M330 400H760L748 574C680 580 600 600 520 604C440 606 380 600 330 590Z","#0d0f14",op=0.62))+circle(642,498,6,"#ffe9b8")+line("M640 648C660 650 676 648 690 645",6)+"".join(line(f"M{560+i*15} {720+(i%3)*9}l5 7M{600+i*14} {696+(i%2)*10}l5 7",3,"#5a3d26",0.7) for i in range(6))+hair("#1a1512")+ear(sk="#a9815c")
    out+=shp("M240 800C230 690 280 600 330 590C360 690 450 780 600 830L560 960C420 950 290 900 240 800Z",c,10)+hat("M240 800C230 690 280 600 330 590C330 700 380 830 560 960C420 950 290 900 240 800Z",50,13,3.8)+shp("M600 830L720 770C740 800 744 850 730 880L620 960L560 960Z",c,9)+line("M560 960L540 1000M640 950L700 1000",7)+line("M700 1000V940",5,INK,0.6)
    return out+g(fedora(),"translate(20 -112) rotate(4 500 500) scale(0.98)")+line("M694 644L800 666",13)+line("M694 644L800 666",7,CREAM)+circle(803,667,7,"#f0862e")+path("M806 654C830 600 790 560 826 500C850 450 820 400 850 340",stroke="#ffffff",w=11,op=0.5)
def sleuth():
    c,d=lin([(0,"#2f6b6a",1),(1,"#153a3b",1)]); h,d2=lin([(0,"#d9a441",1),(1,"#9a6a1f",1)]); out=d+d2+shp("M100 1000C120 870 240 800 360 776L540 786C700 806 820 890 840 1000Z",c,10)+hat("M100 1000C120 870 240 800 360 776C300 850 270 920 280 1000Z",60,13,3.6)+face("#8a5a3c","#4f2f1c",nose=-8,lip=10,chin=-4,brow=-6,neck=-24)+shp("M320 780C400 820 470 826 540 800L600 960L440 1000Z",CREAM,8)+shp("M300 770C380 860 440 930 470 1000H250C240 910 250 830 300 770Z",c,9)+shp("M546 796L620 850L600 1000H500C540 930 556 860 546 796Z",c,9)
    out+=shp("M620 420C540 400 400 400 330 470C290 560 300 660 350 700C420 716 510 690 560 640C540 600 530 560 560 520C600 500 640 470 620 420Z","#17110f",9)+"".join(line(dd,5,"#5a443a",0.9) for dd in("M350 500C330 580 340 640 380 680","M400 490C380 570 390 640 440 684","M460 480C430 560 450 620 500 670"))+eye(636,494,1)+brow("M606 464C630 450 658 450 678 460",9,"#17110f")+shp("M704 626C690 620 672 630 660 646C674 664 692 670 704 664C706 654 700 648 692 645C700 640 706 634 704 626Z","#a32a2a",5)+circle(520,700,15,BRASS_L,1,f'stroke="{INK}" stroke-width="5"')
    out+=shp("M290 520C270 330 380 200 520 200C660 200 730 320 706 440C600 430 440 450 290 520Z",h,10)+shp("M280 530C420 450 610 430 716 446C730 464 728 480 712 484C600 480 440 500 300 566C276 566 270 546 280 530Z",h,9)+hat("M290 520C270 330 380 200 520 200C400 260 360 380 380 486Z",60,12,3.6,"#5a3a10",0.9)+shp("M296 480C430 420 600 396 712 410L710 446C600 430 440 450 292 520Z",INK,6)+shp("M430 440C380 380 400 330 450 340C500 350 510 400 480 440Z",c,7)+shp("M480 440C520 380 580 380 580 420C580 460 520 470 480 450Z",c,7)+circle(480,436,18,BRASS_L,1,f'stroke="{INK}" stroke-width="6"')
    big=clip(ell(385,385,280,280),rect(100,100,600,600,"#8a5a3c")+path("M150 420C230 260 420 230 600 350C560 480 330 560 150 420Z",CREAM,INK,12)+circle(410,374,104,"#5a3018",1,f'stroke="{INK}" stroke-width="10"')+circle(418,370,48,INK)+circle(446,336,20,"#ffffff")+line("M140 420C220 250 420 215 612 346",20)+"".join(line(f"M{x} {y}l{dx} {dy}",13) for x,y,dx,dy in((250,300,-24,-54),(340,262,-10,-62),(440,254,10,-62),(530,290,30,-54)))+line("M190 210C300 120 470 110 590 200",26,"#17110f"))
    return out+g(big,"translate(470 330) scale(0.44)")+g(magnifier(),"translate(470 330) scale(0.44)")
def irregular():
    c,d=lin([(0,"#8a7a5c",1),(1,"#544731",1)]); t,d2=tweed("#7d8a84","#4d5a55","#93271f",40,12); out=d+d2+shp("M180 1000C200 890 290 830 380 810L540 816C660 840 760 900 780 1000Z",c,10)+shp("M560 900l70 -20l20 80l-80 16Z","#93271f",7)+line("M566 910l78 44M572 960l64 -66",4)+face("#ecc5a0","#b07f58",nose=-22,tip=-14,lip=0,chin=-18,jaw=0,brow=-10,neck=-34)+shp("M320 770C390 820 460 830 530 806L560 880C470 920 380 900 300 850Z","#5d7f86",8)
    out+=shp("M650 380C560 360 400 370 330 440C296 520 300 610 340 670L400 640C420 580 440 560 470 540L520 460L560 500L590 440L640 470Z","#a3602e",8)+ear(490,560,"#ecc5a0")+eye(630,500,1.15)+brow("M602 460C624 446 652 446 672 458",10,"#7a4420")+line("M612 640C634 670 664 672 688 648",7)+line("M606 632l10 14",5)+"".join(circle(x,y,5,"#b07f58") for x,y in((620,560),(640,572),(604,580),(660,560)))+path("M560 690C580 700 600 690 610 680",stroke="#5d5140",w=16,op=0.35)
    return out+shp("M650 420C740 414 800 440 826 476C832 494 818 500 800 494C750 470 700 470 640 470Z",t,9)+shp("M280 470C230 380 260 240 420 210C580 190 700 260 720 350C724 390 700 420 660 430C540 410 400 420 300 480Z",t,10)+hat("M280 470C230 380 260 240 420 210C340 260 320 360 350 450Z",60,12,3.6)+circle(480,206,18,"#4d5a55",1,f'stroke="{INK}" stroke-width="6"')+line("M480 210C470 280 440 350 400 420M490 212C560 260 600 330 620 418",4,INK,0.6)
def hound(eyes="#ffcf4a"):
    fire=glow(930,310,150,"#a8f0b0",0.55)+glow(868,286,90,"#d8ffb0",0.4)
    b="M60 640C110 610 170 560 210 500C196 420 240 356 330 352C480 350 620 340 716 290C750 240 790 214 822 180L842 232C872 236 896 246 908 262L966 288C980 302 976 336 956 348L896 366C892 440 862 490 820 520C800 560 800 600 806 660L816 790L870 812C876 830 866 840 850 840H770C756 760 740 700 716 640C700 700 690 740 706 800L744 820C748 834 740 842 726 842H664C650 780 640 700 640 620C560 640 440 640 370 610C340 660 330 690 350 740C340 780 330 800 334 822L366 834C370 846 360 852 348 852H280C272 800 280 770 290 740C270 700 262 660 262 620C240 680 210 700 196 730C186 770 176 800 180 826L210 838C214 850 204 856 192 856H128C120 800 130 760 146 720C160 680 170 640 180 600C150 640 110 660 66 664Z"
    u,d=lin([(0,"#2c2f3a",1),(1,"#0c0d12",1)]); return "<g transform=\"translate(-6 30) scale(0.94)\">"+fire+d+shp(b,u,9)+hat("M210 500C200 440 240 380 330 370C480 360 640 380 740 340C700 420 560 440 440 440C340 440 260 470 210 500Z",10,12,3.6,"#59606f",0.9)+circle(868,286,20,eyes,0.35)+circle(868,286,9,eyes)+shp("M960 330L890 352L886 340L900 334L904 346L918 330L922 342L936 326L940 336Z",CREAM,3)+line("M880 356C872 370 868 380 866 392",5,"#cfe8d0",0.8)+line("M330 470C330 540 344 580 370 610M640 620C620 560 630 500 660 460",5,"#59606f",0.7)+"</g>"
# ================= small standing figures for scenes (100 units tall, feet at 0, facing right) =================
def shade_man(c=INK,hat_="fedora",rim=None):
    h={"fedora":"M-12 -88.5C-9 -91 -6.5 -91 -6 -91.5C-6.4 -96 -4.6 -99.6 -1.6 -99.4C0 -98.6 1 -98.8 2.6 -99.6C5.8 -99.8 6.8 -96 6.4 -91.6C9 -91.4 12 -90 14 -87.4C10 -88 6 -88.6 0 -88C-5 -87.6 -9 -87.2 -12 -88.5Z","bowler":"M-9 -89.4C-7.6 -90 -6.4 -90 -6 -90.4C-6.6 -96.4 -3.4 -99.6 0.4 -99.6C4.4 -99.6 7 -96.4 6.4 -90.4C7.4 -90 9 -90 10 -89.6C9.6 -87.6 -8 -87.4 -9 -89.4Z","top":"M-10 -89.6C-8 -90.4 -6.8 -90.6 -6.2 -91L-6.8 -106C-3 -107 3.6 -107 7.4 -106L6.6 -91C7.6 -90.6 9.4 -90.4 11 -89.4C8 -87.4 -7.4 -87.2 -10 -89.6Z"}[hat_]
    b="M-3.4 -79C-9 -77.4 -13 -74 -14 -68L-15.6 -46C-15.8 -43.6 -14.4 -42 -12.8 -42L-12 -20C-8 -18.6 -6 -18.4 -4.6 -18.4L-5.4 -3.4C-6.6 -2 -6 0 -4.4 0H3.6C3.8 -2 2 -2.6 0.4 -3.2L1.2 -18.2L2.6 -18.2L4.6 -3.4C3.8 -2 4.4 0 5.8 0H13.6C13.8 -2 12 -2.8 9.8 -3.2L9.6 -18.6C11.4 -19 12.6 -19.4 13 -20L13 -42C14.6 -42 15.6 -43.6 15.4 -46L14 -68C13 -74 9 -77.4 4 -79Z"
    hd="M-5 -90C-5.8 -84 -4 -80.4 -3.4 -77L4.4 -77C4.6 -79 5.4 -79.8 6.6 -80.6C7.2 -82 6.8 -83 7 -84L8.6 -85.2L7 -88.6V-91Z"
    return path(b,c)+path(hd,c)+path(h,c)+(path("M4 -79C9 -77.4 13 -74 14 -68L15.4 -46C15.6 -43.6 14.6 -42 13 -42L13 -20",stroke=rim,w=0.9,op=0.8)+path("M8.6 -85.2L7 -88.6M6.4 -91.6C9 -91.4 12 -90 14 -87.4",stroke=rim,w=0.8,op=0.8) if rim else "")
def fig_holmes(c=INK,rim=None,cane=True):
    b="M-3 -80C-9 -78 -12 -74 -14 -66L-18 -46C-19 -43 -17 -41.6 -13 -41L-12.4 -17C-9 -15.6 -7 -15.4 -5 -15.4L-5.6 -3.4C-6.6 -2 -6 0 -4.4 0H3.6C3.8 -2 2 -2.6 0.4 -3.2L1.4 -15.4L2.6 -15.4L4.6 -3.4C3.8 -2 4.4 0 5.8 0H13.6C13.8 -2 12 -2.8 9.8 -3.2L9.4 -16C11 -16.4 12 -17 12.4 -17.4L13 -41C17 -41.6 19 -43 18 -46L13 -66C11 -74 9 -78 4 -80Z"
    hd="M-4.6 -91C-5.6 -84 -4 -80.4 -3.4 -77L4.4 -77C4.6 -79 5.4 -79.4 6.8 -80C7.6 -81.6 7 -82.8 7.2 -84L9.8 -85.4L7.6 -88.6V-92Z"; h="M-12.6 -87.6C-10 -90.6 -7.4 -91.6 -6 -92C-6 -97.6 -3 -100.4 0.4 -100.4C4.6 -100.4 7.4 -97.4 7.2 -92.4C10 -92 13 -90.6 14 -89C12 -88.6 9 -89.6 6 -89.8C1 -90 -6 -89 -12 -86.8ZM-1 -100C-3.6 -103 -5.6 -102 -4.6 -100.4C-3.6 -99.4 -2 -99.6 0.4 -100C2.6 -99.4 4.4 -99.4 5.4 -100.6C6 -102 4 -103 1.4 -100Z"
    p="M7.4 -82.4C10 -82 10.6 -79 12.4 -78.6C14.4 -78.4 15 -80 15 -82.4L18.6 -82.6C18.6 -78 16.6 -75.4 13 -75.6C9.4 -75.8 9.6 -80 7.2 -81Z"
    return path(b,c)+path(hd,c)+path(h,c)+path(p,c)+(path("M15 -47L24 0",stroke=c,w=1.5) if cane else "")+(path("M4 -80C9 -78 11 -74 13 -66L18 -46C19 -43 17 -41.6 13 -41L12.4 -17.4",stroke=rim,w=0.9,op=0.85)+path("M9.8 -85.4L7.6 -88.6M7.2 -92.4C10 -92 13 -90.6 14 -89",stroke=rim,w=0.8,op=0.85) if rim else "")
def fig_lady(c=INK,rim=None):
    b="M-2.6 -76C-7 -74 -8.4 -70 -8 -64C-7 -58 -5.4 -55 -5 -52C-9 -40 -14 -20 -18 -1C-10 1 10 1 17 -1C14 -20 9 -40 5.6 -52C6 -56 8.4 -58 8.8 -64C9 -70 7 -74 3 -76Z"; a="M7 -72C12 -68 14 -60 12 -54L9 -48L6.6 -50L8.6 -58L5 -66Z"; hd="M-4 -86C-5 -81 -3 -78 -2.6 -74H3.2C3.4 -77 4.4 -78 5.4 -78.6C6 -80 5.8 -81 6 -82L7.2 -83L6 -86.4Z"; h="M-12 -86C-8 -89 -4.6 -90 -4 -90.4C-3.6 -94 0 -95.6 3 -94.6C5.6 -93.6 6.4 -91.4 6.4 -90C10 -89.4 12.6 -88 13.4 -86C6 -88 -6 -87 -12 -86ZM-2 -93C-8 -96 -12 -101 -10 -104C-5 -103 0 -99 1.6 -94Z"
    return path(b,c)+path(a,c)+path(hd,c)+path(h,c)+(path("M3 -76C7 -74 9 -70 8.8 -64C8.4 -58 6 -56 5.6 -52C9 -40 14 -20 17 -1",stroke=rim,w=0.9,op=0.85) if rim else "")
def fig_hound(c="#0c0d12",eyes="#ffcf4a"): return g(path("M60 640C110 610 170 560 210 500C196 420 240 356 330 352C480 350 620 340 716 290C750 240 790 214 822 180L842 232C872 236 896 246 908 262L966 288C980 302 976 336 956 348L896 366C892 440 862 490 820 520C800 560 800 600 806 660L816 790L870 812C876 830 866 840 850 840H770C756 760 740 700 716 640C700 700 690 740 706 800L744 820C748 834 740 842 726 842H664C650 780 640 700 640 620C560 640 440 640 370 610C340 660 330 690 350 740C340 780 330 800 334 822L366 834C370 846 360 852 348 852H280C272 800 280 770 290 740C270 700 262 660 262 620C240 680 210 700 196 730C186 770 176 800 180 826L210 838C214 850 204 856 192 856H128C120 800 130 760 146 720C160 680 170 640 180 600C150 640 110 660 66 664Z",c)+circle(868,286,26,eyes,0.35)+circle(868,286,11,eyes),"scale(0.1) translate(-500 -856)")
def hansom(c=INK,lamp=True,rim=None):
    """Cab and horse, about 200 wide and 100 tall, ground at 0, moving right."""
    wh=lambda x,r:"".join(path(ell(x,-r,q,q),"none",c,w) for q,w in((r-1.2,2.6),))+"".join(path(f"M{x} {-r}L{f2(x+(r-2)*math.cos(i*TAU/12))} {f2(-r+(r-2)*math.sin(i*TAU/12))}",stroke=c,w=1) for i in range(12))+path(ell(x,-r,3,3),c)
    cab=path("M-78 -30L-82 -78C-82 -84 -78 -86 -72 -86H-44C-38 -86 -36 -82 -35 -76L-30 -52C-24 -50 -20 -42 -20 -34L-14 -30L-14 -26L-40 -22H-70Z",c)+path("M-66 -78H-50L-46 -58H-66Z","#f4bb4e" if lamp else "#59626e",op=0.9)+path("M-20 -30C0 -44 30 -50 62 -46",stroke=c,w=1.8)+path("M-30 -52L-24 -54",stroke=c,w=2)
    driver=path("M-84 -84L-98 -88L-96 -80Z",c)+g(path("M-9 0C-10 -14 -8 -24 -2 -28H4C10 -24 10 -16 9 -8L16 -4V2H-4Z",c)+path("M-3 -28V-36H5V-28Z",c)+path("M-7 -35.4H9V-37.4H6V-47H-4V-37.4H-7Z",c),"translate(-84 -84)")+path("M-70 -96C-40 -100 10 -80 74 -66",stroke=c,w=0.7)+path("M-72 -98L-34 -124C-30 -122 -20 -110 -16 -100",stroke=c,w=0.9)
    horse=path("M14 -52C20 -60 40 -58 56 -60C64 -62 70 -72 76 -80L80 -86L82 -82C88 -80 94 -72 98 -66C99 -62 95 -60 91 -62L84 -64C84 -56 82 -50 78 -44C80 -36 86 -32 84 -26L78 -16L74 -17L78 -27L70 -36C68 -30 70 -16 71 -4L75 0H67L64 -20L60 -36C48 -34 38 -36 32 -38C30 -30 34 -24 32 -18L26 -3L30 0H22L25 -18C24 -24 20 -28 20 -34C16 -28 14 -22 10 -16L6 -4L9 0H1L4 -18C8 -28 12 -36 12 -44C8 -44 4 -36 2 -26C0 -36 4 -52 14 -52Z",c)+path("M76 -80C70 -78 62 -70 58 -61",stroke=c,w=3)
    return wh(-52,24)+cab+driver+horse+(glow(-28,-58,22,"#ffd978",0.9)+circle(-28,-58,2.6,"#fff1b8") if lamp else "")
# ================= a stick-figure cipher of our own (the idea is Conan Doyle's, the figures and the key are not) =================
_ARM={"u":(-18,-22),"o":(-20,-2),"d":(-13,16),"h":None}; _LEG={"s":(-7,30),"w":(-15,27),"k":(-24,14),"b":None}
CIPHER=dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ",["uuss","ddss","ooss","udss","duss","uoss","ouss","doss","odss","hhss","huss","uhss","hdww","uuww","ddww","ooww","udkw","duwk","ookw","oowk","uukw","ddwk","hoks","ohsk","uubb","ddbs"]))
def dancer(ch,flag=False,col=INK,w=6.4):
    """One letter as a figure about 84 units tall, feet near y=0. flag marks the last letter of a word."""
    a1,a2,l1,l2=CIPHER[ch]; sh=(0,-46); hp=(0,-26); out=circle(0,-66,10.5,col)+line("M0 -56V-26",w,col); hand=None
    for a,s in((a1,1),(a2,-1)):
        if _ARM[a] is None: out+=line(f"M0 -46L{-15*s} -40L{-3*s} -29",w,col); e=(-15*s,-40)
        else: x,y=_ARM[a]; e=(x*s,sh[1]+y); out+=line(f"M0 -46L{f2(e[0]*0.55)} {f2(sh[1]+y*0.32)}L{f2(e[0])} {f2(e[1])}",w,col)
        if s==-1: hand=e
    for a,s in((l1,1),(l2,-1)):
        if _LEG[a] is None: out+=line(f"M0 -26L{-13*s} -18L{-9*s} -2L{-17*s} -1",w,col)
        else: x,y=_LEG[a]; out+=line(f"M0 -26L{f2(x*0.5*s)} {f2(-26+y*0.42)}L{f2(x*s)} {f2(-26+y)}l{-5*s} 1",w,col)
    if flag: x,y=hand; out+=line(f"M{f2(x)} {f2(y+6)}V{f2(y-34)}",3,col)+path(f"M{f2(x)} {f2(y-34)}L{f2(x+19)} {f2(y-28)}L{f2(x)} {f2(y-20)}Z",col)
    return out
def dance(msg,x,y,s=1,gap=50,col=INK,anchor="mid"):
    """A message; the last letter of every word but the last carries a flag."""
    W=msg.upper().split(); L=[(c,i==len(w)-1 and k<len(W)-1) for k,w in enumerate(W) for i,c in enumerate(w)]; x0=x-(len(L)-1)*gap*s/2 if anchor=="mid" else x
    return "".join(g(dancer(c,fl,col),f"translate({f(x0+i*gap*s)} {f(y)}) scale({f2(s)})") for i,(c,fl) in enumerate(L))
assert len(set(CIPHER.values()))==26
