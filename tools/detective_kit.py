"""Original artwork for the detective collection: casebook plates, elements, cipher, scenes, posters, patterns and loops.
usage: detective_kit.py fontcache [type ...]   -> assets/detective_kit/{casebook,elements,cipher,scenes,posters,patterns,loops}/*.svg + kit.json
Then: node tools/detective_render.js   (WebP exports). Fonts (OFL / Apache 2.0) are converted to outlines, so the SVGs need none."""
import collections, shutil
from detective_art import *
import detective_art as DA
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),".."); OUT=ROOT+"/assets/detective_kit"
def em(b,x,y,s,r=0,flip=False): return g(b,f"translate({f(x)} {f(y)}) rotate({f(r)}) scale({f2(-s if flip else s)} {f2(s)}) translate(-500 -500)")   # a 1000-box element, centred
def fig(b,x,y,h,flip=False): k=h/100; return g(b,f"translate({f(x)} {f(y)}) scale({f2(-k if flip else k)} {f2(k)})")                                    # a 100-unit figure standing at x, y
def sky(w,h,S): u,d=lin(S); return d+rect(0,0,w,h,u)
def fogbank(w,y,h,col,op,seed,n=16,x0=0):
    """Soft layered mist: wide radial ellipses, no filters."""
    r=random.Random(seed); u,d=rad([(0,col,op),(0.55,col,op*0.45),(1,col,0)]); out=d
    for i in range(n): rx=r.uniform(0.18,0.42)*w; out+=f'<ellipse cx="{f(x0+r.uniform(-0.05,1.05)*w)}" cy="{f(y+r.uniform(-0.5,0.5)*h)}" rx="{f(rx)}" ry="{f(h*r.uniform(0.18,0.42))}" fill="{u}"/>'
    return out
def stars(w,h,n,seed,col="#dfe8ee"): r=random.Random(seed); return "".join(circle(r.uniform(0,w),r.uniform(0,h),r.uniform(0.8,2.2),col,round(r.uniform(0.3,0.9),2)) for _ in range(n))
def rain(w,h,seed,n,col="#c9d8de",ang=0.18,L=(26,70),op=(0.12,0.4),wd=2):
    r=random.Random(seed); out=""
    for _ in range(n): x,y,l=r.uniform(-60,w+60),r.uniform(-40,h),r.uniform(*L); out+=f'<line x1="{f(x)}" y1="{f(y)}" x2="{f(x-l*ang)}" y2="{f(y+l)}" stroke="{col}" stroke-width="{wd}" stroke-opacity="{r.uniform(*op):.2f}" stroke-linecap="round"/>'
    return out
def terrace(x0,x1,y,h,seed,col,edge,lit,p=0.3,k=1.0,doors=True):
    """A row of Georgian houses, flat, standing on y."""
    r=random.Random(seed); out=""; x=x0
    while x<x1:
        w=r.choice((3,3,4))*46*k+34*k; H=h*r.uniform(0.86,1.08); t=y-H; out+=rect(x,t,w+1,H+2,col)+rect(x-3*k,t,w+7*k,8*k,edge)
        cx=x+r.choice((0.12,0.7))*w; out+=rect(cx,t-46*k,44*k,48*k,col)+"".join(rect(cx+4*k+i*13*k,t-62*k,8*k,18*k,edge) for i in range(3))
        n=int((w-34*k)/(46*k)+0.5); rows=max(2,int((H-20*k)/(74*k)))
        for j in range(rows):
            for i in range(n):
                if doors and j==rows-1 and i==0: wx=x+24*k; out+=rect(wx,y-62*k,24*k,62*k,edge)+path(f"M{f(wx)} {f(y-62*k)}a{f(12*k)} {f(12*k)} 0 0 1 {f(24*k)} 0Z",lit if r.random()<0.6 else edge); continue
                on=r.random()<p; hh=(46 if j else 34)*k; wy=t+24*k+j*74*k; out+=rect(x+24*k+i*46*k,wy,22*k,hh,lit if on else edge,0,0.95 if on else 0.8)+(line(f"M{f(x+35*k+i*46*k)} {f(wy)}v{f(hh)}M{f(x+24*k+i*46*k)} {f(wy+hh/2)}h{f(22*k)}",1.8*k,col))
        x+=w
    return out
def cobbles(x0,x1,y0,y1,seed,dark,light,hi,n=9):
    r=random.Random(seed); out=""; y=y0; i=0
    while y<y1:
        t=(y-y0)/(y1-y0); hh=lerp(5,26,t); ww=hh*3.1; x=x0-r.uniform(0,ww)
        while x<x1:
            c=mix(dark,light,r.random()*0.7); out+=f'<ellipse cx="{f(x+ww/2)}" cy="{f(y+hh/2)}" rx="{f(ww*0.46)}" ry="{f(hh*0.42)}" fill="{c}"/>'
            if hi and r.random()<0.30: out+=f'<ellipse cx="{f(x+ww*0.46)}" cy="{f(y+hh*0.36)}" rx="{f(ww*0.22)}" ry="{f(hh*0.1)}" fill="{hi}" opacity="{r.uniform(0.2,0.7):.2f}"/>'
            x+=ww
        y+=hh*0.86; i+=1
    return rect(x0,y0,x1-x0,y1-y0,dark)+out
def hills(w,base,amp,seed,n=7,h=2000,x0=-40):
    r=random.Random(seed); P=[(x0+(w+80)*i/(n-1),base+r.uniform(-amp,amp)) for i in range(n)]; return smooth(P,False,1.0)+f"L{f(w+60)} {f(h)}L{f(x0)} {f(h)}Z"
def tor(x,y,s,col,edge):
    B=[(-150,0,120,60),(-60,0,140,74),(60,0,120,58),(-120,-56,130,54),(-10,-68,110,60),(-90,-104,104,44),(-20,-122,70,40)]; return g("".join(path(f"M{bx+6} {by}Q{bx-4} {by-bh*0.6:.0f} {bx+12} {by-bh}L{bx+bw-16} {by-bh+6}Q{bx+bw+6} {by-bh*0.5:.0f} {bx+bw-4} {by}Z",col,edge,3) for bx,by,bw,bh in B),f"translate({f(x)} {f(y)}) scale({f2(s)})")
def moon(x,y,r,col="#f2ead0",op=0.5): return glow(x,y,r*3.4,col,op)+circle(x,y,r,col)+circle(x-r*0.3,y-r*0.2,r*0.16,"#d9cfae",0.7)+circle(x+r*0.28,y+r*0.26,r*0.22,"#d9cfae",0.6)+circle(x+r*0.1,y-r*0.46,r*0.1,"#d9cfae",0.6)
def skyline(w,y,seed,col,k=1.0,paul=None,clock=None):
    r=random.Random(seed); out=""; x=-20
    while x<w: ww=r.uniform(40,130)*k; hh=r.uniform(40,120)*k; out+=rect(x,y-hh,ww+1,hh+2,col)+(rect(x+ww*0.3,y-hh-20*k,14*k,22*k,col) if r.random()<0.6 else "")+(poly([(x,y-hh),(x+ww/2,y-hh-ww*0.3),(x+ww,y-hh)],col) if r.random()<0.4 else ""); x+=ww
    if paul: X=paul; out+=g(rect(-120,-120,240,122,col)+rect(-58,-176,116,60,col)+path("M-62 -176C-62 -260 -30 -290 0 -296C30 -290 62 -260 62 -176Z",col)+rect(-13,-330,26,40,col)+path("M-10 -330L0 -372L10 -330Z",col)+line("M0 -372V-394M-9 -384H9",4,col)+"".join(rect(s*98-16,-190,32,72,col)+path(f"M{s*98-16} -190L{s*98} -226L{s*98+16} -190Z",col) for s in(-1,1)),f"translate({f(X)} {f(y)}) scale({f2(k)})")
    if clock: X=clock; out+=g(rect(-22,-300,44,302,col)+rect(-27,-306,54,62,col)+path("M-27 -306L-16 -336H16L27 -306ZM-14 -336L0 -392L14 -336Z",col)+circle(0,-276,18,"#f4dfa0"),f"translate({f(X)} {f(y)}) scale({f2(k)})")
    return out
# =============== CASEBOOK: twelve plates, 1200 x 1200 ===============
IW,IH=1080,900                                                                                                  # picture area inside the frame
def plate(n,title,year,body,bg=PAPER,fg=INK,ac=BLOOD):
    b=rect(0,0,1200,1200,bg)+speckle(1200,1200,n*7,160,["#8a6b3c","#5d4527"],(0.8,2.6),(0.06,0.24))+line("M24 24H1176V1176H24Z",5,fg)+line("M36 36H1164V1164H36Z",2,fg)
    b+=g(clip(f"M0 0H{IW}V{IH}H0Z",body),"translate(60 60)")+line(f"M60 60H{60+IW}V{60+IH}H60Z",6,fg)
    num=["I","II","III","IV","V","VI","VII","VIII","IX","X","XI","XII"][n-1]; b+=text(title,"fell",78,600,1060,fg,maxw=850)+line("M170 1108H500M700 1108H1030",2.5,fg)+text(f"{year}","fellr",40,600,1121,ac,0.06)+circle(116,1072,40,ac)+text(num,"fell",40,116,1086,bg,maxw=62)+circle(1084,1072,40,ac)+em(DA.magnifier(),1088,1076,0.056)
    return b
def wallpaper(w,h,a,b,s=120):
    m=path("M60 10C80 40 96 44 90 66C86 84 70 84 60 74C50 84 34 84 30 66C24 44 40 40 60 10Z",b)+path("M60 74C66 92 62 104 60 114C58 104 54 92 60 74Z",b)+circle(0,60,5,b)+circle(120,60,5,b)+path("M0 0C10 14 10 24 0 30C-10 24 -10 14 0 0ZM120 0C130 14 130 24 120 30C110 24 110 14 120 0Z",b); u,d=tile(120,120,rect(0,0,120,120,a)+m,0,s/120); return d+rect(0,0,w,h,u)
def c_scarlet():
    b=wallpaper(IW,IH,"#c9a455","#b48b3c")+"".join(path(smooth([(x,0),(x+30,40),(x+10,120),(x+46,190),(x-10,240),(x-50,150),(x-30,60)]),"#a8854a",op=0.8)+path(smooth([(x,0),(x+30,40),(x+10,120),(x+46,190)],False),"none","#7a5a24",3) for x in(150,560,960))+fogbank(IW,120,300,"#5d6b32",0.4,3,9)
    v=rad([(0,"#120c06",0),(0.55,"#120c06",0.2),(1,"#120c06",0.92)],0.36,0.42,0.75); b+=glow(330,360,520,"#ffd98a",0.5)
    d="M0 -4L-6 126M0 0C70 -14 78 52 6 60C40 74 66 100 86 130|M0 128L46 -4L88 130M18 84L72 80|M84 14C40 -20 -4 20 0 66C4 120 50 140 90 110|M0 -2L-4 130M80 -8L78 128M-2 62L80 56|M80 -4L0 0L-2 126L84 122M0 60L60 56"
    for i,q in enumerate(d.split("|")): x=300+i*142; b+=g(line(q,19,"#7a100c")+line(q,10,"#a81c14"),f"translate({x} {236+(-1)**i*8}) rotate({(-1)**i*3}) scale(1.16)")
    b+="".join(line(f"M{x} {y}v{l}",7,"#7a100c")+circle(x,y+l,5,"#7a100c") for x,y,l in((312,384,60),(474,388,34),(728,384,80),(868,380,44)))
    b+=rect(0,640,IW,22,"#4a2f18")+rect(0,662,IW,300,"#2a1a0f")+"".join(line(f"M0 {y}H{IW}",3,"#140b05",0.8) for y in range(700,900,52))+fig_shadow(700,880)
    b+=v[1]+rect(0,0,IW,IH,v[0])+em(DA.holmes(False),230,690,0.62)+arm(640,690)+em(DA.magnifier(),640,560,0.36,45)+fist(640,676)
    return b+circle(820,800,22,"none",1,'stroke="#f0cf6a" stroke-width="9"')+circle(812,790,4,"#fff")+glow(820,800,70,"#ffe9a8",0.5)
def arm(x,y): u,d=tweed("#8f8468","#5e553f",s=30); return d+shp(f"M{x-150} 960L{x-30} {y+30}L{x+40} {y+44}L{x+30} 960Z",u,8)+shp(f"M{x-42} {y+16}L{x+44} {y+30}L{x+36} {y+66}L{x-54} {y+50}Z",CREAM,7)
def fist(x,y): return shp(smooth([(x-34,y-30),(x+6,y-44),(x+38,y-26),(x+44,y+10),(x+30,y+40),(x-30,y+34),(x-44,y+2)]),SKIN,7)+"".join(line(f"M{x-6} {y-22+i*18}h40",4,SKIN_D) for i in range(3))
def fig_shadow(x,y): return path(f"M{x} {y}C{x+80} {y-30} {x+200} {y-34} {x+330} {y-20}C{x+340} {y} {x+180} {y+20} {x} {y}Z","#0c0704",op=0.7)
def launch(c=INK,lamp=True): return g(path("M-190 -34H150C176 -34 200 -44 214 -56L190 0H-176Z",c)+path("M-150 -36V-74H-20L-6 -36Z",c)+"".join(rect(x,-66,18,18,"#f4bb4e") for x in(-136,-106,-76,-46))+path("M20 -36L26 -150H58L64 -36Z",c)+rect(22,-156,40,12,BLOOD)+path("M100 -36C98 -62 104 -72 112 -74V-90H126V-74C134 -70 138 -60 138 -36Z",c)+(circle(166,-58,9,"#fff1b8") if lamp else ""),"")
def water(w,y,h,seed,cols,n=70):
    r=random.Random(seed); return "".join(line(f"M{f(x)} {f(q)}q{f(l/4)} {f(-4-t*6)} {f(l/2)} 0t{f(l/2)} 0",1.6+t*3,r.choice(cols),round(r.uniform(0.35,0.85),2)) for i in range(n) for t in [i/n] for x,q,l in [(r.uniform(-60,w),y+8+t*t*h,r.uniform(30,80)*(1+t*2))])
def c_four():
    b=sky(IW,IH,[(0,"#0f1d24",1),(0.5,"#2f4a48",1),(0.62,"#7d8a60",1),(1,"#7d8a60",1)])+moon(820,170,52,"#f0e6b0",0.45)+fogbank(IW,360,180,"#a8b38a",0.4,8)+skyline(IW,540,5,"#1c2f30",1.15,300,None)+rect(0,540,IW,400,"#16292b")+water(IW,540,360,4,["#54705f","#9aa878","#0c1a1c"],90)
    u,d=lin([(0,"#fff1b8",0.85),(1,"#fff1b8",0)],0,0,1,0); b+=d+poly([(560,646),(1090,560),(1090,770)],u)
    puff=lambda x,y,s: "".join(glow(x-i*30*s-i*i*2.4,y-i*15*s-(i%2)*10,(44+i*15)*s,"#0c1517",0.95-i*0.055) for i in range(13))
    b+=puff(384,540,1)+g(launch("#0a1214"),"translate(330 740) scale(1.35)")+"".join(circle(430+i*13,520-(i*37)%90,3.4,"#ffb04a") for i in range(9))+puff(884,566,0.55)+g(launch("#101c1e",False),"translate(860 664) scale(0.72)")
    return b+water(IW,780,120,9,["#9aa878","#2f4a48"],26)+path("M40 772C160 740 240 772 330 756C460 740 560 770 640 750",stroke="#d5dcb8",w=7,op=0.7)+em(chest(),930,770,0.2)
def chest(): u,d=metal_(); return d+shp("M140 480C140 260 860 260 860 480V500H140Z",WOOD,12)+shp(rr(140,500,720,320,10),WOOD_D,12)+"".join(shp(rr(x,300 if 300<x<700 else 330,50,520,4),u,8) for x in(230,475,720))+shp(rr(440,470,120,110,10),u,9)+circle(500,524,16,INK)
def metal_(): return DA.metal()
def frame_oval(body,x,y,s): u,d=metal_(); return g(d+f'<path fill-rule="evenodd" d="{rr(60,-60,880,1160,30)}{ell(500,520,350,450)}" fill="{u}" stroke="{INK}" stroke-width="12"/>'+line(rr(90,-30,820,1100,20),5,BRASS_D)+line(ell(500,520,372,472),7,BRASS_D)+"".join(em(path("M500 500C400 440 380 340 500 280C620 340 600 440 500 500Z",BRASS_L,INK,14),q,z,0.24,a) for q,z,a in((130,20,-45),(870,20,45),(130,1020,-135),(870,1020,135)))+clip(ell(500,520,350,450),rect(0,0,1000,1100,"#cdbf9c")+glow(560,420,460,"#fff4d6",0.9)+g(body,"translate(-30 190) scale(1.06)")),f"translate({f(x)} {f(y)}) scale({f2(s)}) translate(-500 -520)")
def c_scandal():
    b=wallpaper(IW,IH,"#3a1a2c","#54283e",150)+rect(0,0,IW,IH,"#140812",0,0.25)+glow(540,380,560,"#ffcf7a",0.42)+frame_oval(DA.adventuress(),560,400,0.62)
    mask=shp("M-170 -30C-120 -80 -40 -70 0 -40C40 -70 120 -80 170 -30C190 20 150 80 90 80C40 80 20 40 0 30C-20 40 -40 80 -90 80C-150 80 -190 20 -170 -30Z","#17131c",8)+path(ell(-82,8,46,24),"#d9c9a0",INK,6)+path(ell(82,8,46,24),"#d9c9a0",INK,6)+line("M-172 -20C-240 0 -260 60 -230 110M172 -20C230 20 220 80 260 120",8,"#17131c")
    b+=rect(0,770,IW,140,"#2a1410")+rect(0,770,IW,12,"#6b3a22")+g(mask,"translate(230 800) rotate(-10) scale(0.95)")+em(DA.envelope(),850,780,0.30,8)
    return b+"".join(glow(x,y,r_*1.7,"#cfc3c8",0.42) for x,y,r_ in((60,120,120),(170,60,140),(980,90,150),(1040,230,100),(40,300,90)))
def c_red():
    b=rect(0,0,IW,IH,"#cdbb93")+terrace(-20,IW,470,470,3,"#a68d66","#7a6444","#e8d8a8",0.4,1.35,False)+rect(0,470,IW,430,"#8a7350"); r=random.Random(5); u="#22262c"
    b+=shp(rr(380,120,320,350,4),"#3a2a20",9)+paper_(410,150,260,250)+text("THE RED-HEADED","slab",32,540,216,INK,maxw=226)+text("LEAGUE","slab",56,540,268,INK,maxw=226)+text("IS DISSOLVED","slab",32,540,320,BLOOD,maxw=226)+text("October 9, 1890.","fellr",26,540,366,INK)
    for row in range(5):
        k=0.62+row*0.24; y=520+row*96; n=int(IW/(118*k))+2
        for i in range(n):
            x=i*118*k+(row%2)*59*k-30+r.uniform(-8,8); h_=r.choice(["#c8501e","#d9692a","#b03f16","#e07f35","#a8481f","#d2601a"]); s=r.uniform(0.92,1.06)*k
            b+=g(path("M-66 150C-66 76 -40 62 -18 56V20H18V56C40 62 66 76 66 150V260H-66Z",r.choice(["#2a2c34","#3a3430","#23303a","#40352a"]),INK,4)+path("M-20 52C-10 62 10 62 20 52L24 66C10 76 -10 76 -24 66Z",CREAM,INK,3)+path(ell(0,-8,37,45),"#dba47c",INK,4)+path("M-39 6C-48 -50 -22 -64 0 -64C22 -64 48 -50 39 6C36 24 28 32 20 34C10 24 -10 24 -20 34C-28 32 -36 24 -39 6Z",h_,INK,4)+"".join(line(f"M{q} -52C{q*1.3:.0f} -30 {q*1.3:.0f} -6 {q*0.8:.0f} 20",2.6,mix(h_,"#5a1c08",0.5),0.8) for q in(-24,-12,0,12,24))+path(ell(-42,2,8,13),"#dba47c",INK,3)+path(ell(42,2,8,13),"#dba47c",INK,3),f"translate({f(x)} {f(y)}) scale({f2(s)})")
    return b
def paper_(x,y,w,h): return rect(x,y,w,h,CREAM,0,1,f'stroke="{INK}" stroke-width="5"')
def ship(c): return g(path("M-150 0C-130 40 110 44 150 -8L166 -20H-160Z",c)+line("M-90 -10V-210M0 -10V-240M84 -10V-200M150 -20L220 -56",6,c)+"".join(path(f"M{x-w/2} {y}Q{x} {y+10} {x+w/2} {y}L{x+w/2-6} {y+h}Q{x+14} {y+h+12} {x-w/2+6} {y+h}Z",c,op=0.92) for x,y,w,h in((-90,-196,70,50),(-90,-138,90,56),(0,-226,76,54),(0,-164,96,62),(0,-94,104,54),(84,-186,64,48),(84,-130,84,56))),"")
def c_pips():
    b=rect(0,0,IW,IH,"#3a2a22"); win=sky(620,560,[(0,"#1a2b33",1),(0.6,"#4b6a6b",1),(1,"#27434a",1)])+g(fogbank(700,150,300,"#8fa8a4",0.4,5,8),"")+g(ship("#0f1d22"),"translate(330 420) rotate(-13) scale(1.0)")+path(smooth([(-20,430),(120,390),(260,452),(400,408),(520,460),(660,410),(660,620),(-20,620)]),"#16292f")+path(smooth([(-20,500),(160,470),(320,520),(480,478),(660,520),(660,640),(-20,640)]),"#0e1d22")+rain(620,560,4,110,"#cfe0e0",0.4,(30,90),(0.25,0.6),2.6)
    b+=wallpaper(IW,640,"#4a372a","#5a4433",110)+rect(210,30,660,600,"#6b4a2e")+rect(210,30,660,600,"none",0,1,f'stroke="{INK}" stroke-width="7"')+g(clip("M0 0H620V560H0Z",win),"translate(230 50)")+line("M540 50V610M230 330H850",16,"#6b4a2e")+line("M540 50V610M230 330H850",3,INK,0.5)+line("M230 50H850V610H230Z",7)
    b+="".join(path(f"M{x0} 0C{x0+s*60} 200 {x0+s*20} 460 {x0-s*50} 640L{x0-s*170} 640V0Z","#7a2a22",INK,7)+"".join(line(f"M{x0-s*(40+i*34)} 0C{x0-s*(20+i*30)} 240 {x0-s*(40+i*28)} 460 {x0-s*(76+i*22)} 640",4,"#4a1410",0.8) for i in range(3)) for x0,s in((190,1),(890,-1)))
    b+=rect(0,640,IW,270,"#5a3420")+rect(0,640,IW,12,"#8a5a34")+"".join(line(f"M0 {y}H{IW}",2.4,"#2a150a",0.7) for y in(700,764,832))+glow(860,560,420,"#ffcf7a",0.4)+em(DA.candle(),880,560,0.42)+em(DA.envelope(),380,740,0.46,-6)
    P="M0 -52C34 -30 36 26 0 46C-36 26 -34 -30 0 -52Z"; return b+"".join(g(shp(P,"#f3a53a",8)+line("M-4 -34C8 -10 8 14 0 34",4,"#8a4a14"),f"translate({x} {y}) rotate({a}) scale(0.85)") for x,y,a in((640,720,30),(710,800,-40),(780,730,75),(600,828,10),(830,840,-15)))
def c_carbuncle():
    r=random.Random(8); b=sky(IW,IH,[(0,"#15263c",1),(0.7,"#3c5f80",1),(1,"#6f92a8",1)])+terrace(-30,IW,620,330,12,"#1f3148","#16243a","#f4bb4e",0.45,1.1)+"".join(path(f"M{x} {290+(x*7)%40}q40 -26 90 0Z","#dfe9f0") for x in range(-20,1080,120))+path(smooth([(-40,640),(200,610),(520,640),(820,606),(1130,640),(1130,960),(-40,960)]),"#e6eef2")+path(smooth([(-40,760),(260,730),(600,770),(900,726),(1130,770),(1130,960),(-40,960)]),"#cfdde6")
    b+=em(DA.gaslamp(),120,440,0.62)+em(DA.goose(),450,560,0.66)+em(DA.gem(),850,650,0.36)
    hat_=g(DA.bowler(),"translate(690 760) rotate(168) scale(0.28 0.30) translate(-500 -500)"); b+=hat_
    return b+"".join(circle(r.uniform(0,IW),r.uniform(0,IH),r.uniform(2,6.5),"#ffffff",round(r.uniform(0.5,0.95),2)) for _ in range(170))
def c_band():
    b=rect(0,0,IW,IH,"#1f2b33")+wallpaper(IW,650,"#22313a","#2b3e48",130)+rect(0,650,IW,250,"#141b20")+"".join(line(f"M0 {y}H{IW}",3,"#0a0f12") for y in(700,760,830)); u,d=lin([(0,"#cfe4ea",0.55),(1,"#cfe4ea",0)],0,0,0.7,1)
    b+=rect(60,90,220,330,"#8fb4c4")+rect(60,90,220,330,"none",0,1,f'stroke="{INK}" stroke-width="16"')+line("M170 90V420M60 255H280",12)+circle(214,160,34,"#f4f0da")+d+poly([(60,90),(280,90),(860,900),(200,900)],u)
    b+=shp(rr(640,110,130,74,4),"#0b0f12",9)+"".join(line(f"M650 {y}H760",7,STEEL_D) for y in(126,142,158,172))+em(DA.snake(),716,420,0.60)
    bed=shp("M600 640H1090V800H600Z","#6b3a24",9)+shp("M560 520C560 480 600 470 620 500V860H560Z","#4a2513",9)+shp("M620 610C700 570 1000 590 1090 600V720C940 760 760 750 620 730Z","#b8c4c4",8)+shp("M630 560C660 530 780 530 800 570C800 610 660 630 630 600Z","#e6ecec",8)+hat("M620 700C800 730 960 720 1090 700V720C940 760 760 750 620 730Z",10,12,3.2)
    b+=bed+fig_dark(DA.fig_holmes("#0b1014","#a9c9d4"),330,880,560)+path("M436 610L560 540",stroke="#0b1014",w=20)+path("M548 552L640 470",stroke="#8a5a30",w=9)
    return b+glow(360,640,10,"#ffd978",0)
def fig_dark(b,x,y,h): return fig(b,x,y,h)
def horse(blaze=True):
    c,d=lin([(0,"#7a4a2c",1),(1,"#3a1f10",1)]); return d+shp("M300 1000C300 800 250 640 330 470C370 380 440 300 480 250L470 150L540 220L570 140L610 250C680 320 760 440 830 560C860 610 850 660 800 670C740 680 690 640 640 600C590 580 550 590 540 640C540 760 640 860 700 1000Z",c,10)+shp("M470 230C380 280 280 420 250 560C230 680 210 860 230 1000H320C300 860 300 720 340 600C360 480 430 360 510 260Z","#1b120c",8)+(shp("M590 260C640 330 720 450 800 590C780 610 750 600 730 580C680 480 620 380 560 300Z",CREAM,6) if blaze else "")+path(ell(618,398,20,15),INK)+circle(624,393,5,"#fff")+line("M812 610C800 620 790 620 780 610M770 660C750 640 720 630 700 634",6)+hat("M330 470C250 640 300 800 300 1000H480C420 860 440 660 540 560C480 540 420 560 380 600Z",60,14,4)+line("M520 560C600 480 640 470 700 480M600 590C640 540 690 500 740 480M560 300C540 400 530 500 540 600",11,"#2f4a6b")
def dogsit(c=INK): return path("M210 860C200 760 220 640 300 540C330 500 340 440 350 380L330 290C330 270 350 262 366 280L400 320C440 300 480 310 500 330L590 370C612 384 606 412 584 420L520 440C510 520 520 600 540 680L560 830L610 850V866H500L470 720C450 780 440 820 440 840L470 852V866H250C170 870 110 850 100 800C130 830 170 850 210 840Z",c)
def c_blaze():
    b=sky(IW,IH,[(0,"#101a2c",1),(0.65,"#2f4a66",1),(1,"#46647a",1)])+stars(IW,360,60,3)+moon(210,170,56)+path(hills(IW,470,46,6),"#1a2c3c")+path(hills(IW,560,26,9),"#13222e")
    b+=shp("M500 80H1100V900H500Z","#4a2f1e",0,"none")+"".join(line(f"M{x} 80V900",4,"#26160c",0.8) for x in range(500,1090,58))+shp("M560 230H1000V900H560Z","#0b0d12",12)+em(horse(),770,480,0.58,0,True)+shp("M560 640H1000V900H560Z","#6b4228",11)+"".join(line(f"M{x} 640V900",5,"#3a2010") for x in range(616,1000,56))+line("M572 660L988 880",22,"#4a2a16")+shp("M470 60H1120V110H470Z","#2a190e",8)
    b+=rect(0,840,IW,80,"#0f1a14")+em(dogsit("#0b0f14"),260,640,0.56)
    return b
def falls(w,h,x,ww,seed,c1="#dfeaec",c2="#8fb0b8"):
    r=random.Random(seed); u,d=lin([(0,c1,1),(0.7,c1,0.95),(1,c1,0.6)]); out=d+path(f"M{f(x-ww/2)} 0C{f(x-ww*0.62)} {f(h*0.4)} {f(x-ww*0.7)} {f(h*0.7)} {f(x-ww*0.8)} {f(h)}H{f(x+ww*0.8)}C{f(x+ww*0.66)} {f(h*0.7)} {f(x+ww*0.6)} {f(h*0.4)} {f(x+ww/2)} 0Z",u)
    for i in range(int(ww/7)): t=r.uniform(-0.48,0.48); y0=r.uniform(-0.1,0.7)*h; l=r.uniform(0.1,0.4)*h; X=lambda y: x+t*ww*(1+0.6*y/h); out+=line(f"M{f(X(y0))} {f(y0)}L{f(X(y0+l))} {f(y0+l)}",r.uniform(2,8),r.choice([c2,"#ffffff",c2,"#6f949e"]),round(r.uniform(0.3,0.8),2))
    return out
def struggle(c=INK): return g(path("M-8 0C-6 -16 -12 -30 -8 -44C-10 -60 -6 -72 2 -78L10 -72C14 -62 10 -50 8 -42L12 -22L22 0H14L2 -20L0 0Z",c)+circle(2,-86,7.6,c)+path("M-9 -88C-6 -96 6 -98 10 -90L16 -87L10 -86L-12 -85Z",c)+path("M4 -72L30 -84L32 -78L8 -62Z",c)+path("M44 0C40 -18 46 -32 40 -46C40 -62 34 -72 26 -78L20 -70C18 -58 24 -48 26 -40L20 -20L8 -2H18L32 -20L36 0Z",c)+circle(25,-87,7.6,c)+path("M16 -92L17 -107H34L35 -92L39 -91V-89H12V-91Z",c)+path("M24 -72L-2 -62L-4 -68L20 -80Z",c)+path("M40 -46C52 -40 56 -26 60 -14L46 -20Z",c),"")
def c_final():
    b=sky(IW,IH,[(0,"#5d7f8a",1),(1,"#9db8b8",1)])+falls(IW,IH,560,300,4)
    L=path("M0 0H470C400 120 440 220 380 330C420 430 340 520 360 640C330 760 380 830 350 900H0Z","#22323a")+path("M1080 0H740C770 130 720 230 790 340C750 430 800 480 770 548C690 540 600 552 500 566C520 600 620 606 700 630C770 660 780 820 800 900H1080Z","#1a272e"); b+=L
    r=random.Random(3); b+="".join(line(f"M{f(x)} {f(y)}l{f(r.uniform(-40,-10))} {f(r.uniform(40,110))}",4,"#3c525c",0.8) for x,y in[(r.uniform(20,350),r.uniform(0,820)) for _ in range(46)]+[(r.uniform(790,1070),r.uniform(0,820)) for _ in range(40)])
    b+=fogbank(IW,860,260,"#e6f0f0",0.75,6,14)+fig(struggle("#0b1216"),590,560,250)+line("M806 560L850 330",9,"#3c525c")
    return b+em(DA.tophat(),470,700,0.10,-34)
def c_hound():
    b=sky(IW,IH,[(0,"#0e1720",1),(0.6,"#31484c",1),(1,"#7b8d78",1)])+moon(300,210,92,"#f0ecc8",0.5)+path(hills(IW,520,40,4),"#22363a")+tor(860,520,1.1,"#1a2b30","#0f1b20")+fogbank(IW,540,120,"#b9c7b4",0.5,4,12)
    b+=path(hills(IW,640,30,12),"#14222a")+"".join(rect(x,y,8,12,"#f4bb4e") for x,y in((120,560),(138,560),(156,560),(138,540)))+path("M96 580V548L112 530H176L190 548V580Z","#14222a",op=0.9)+"".join(rect(x,556,8,12,"#f4bb4e") for x in(112,134,156))+fogbank(IW,680,120,"#b9c7b4",0.55,14,12)
    b+=path("M200 900C300 760 420 700 560 690C760 670 940 700 1090 640V900Z","#0a1216")+em(DA.hound(),640,500,0.62,-3)+glow(890,350,130,"#b8ffb0",0.35)
    r=random.Random(5); return b+"".join(line(f"M{f(x)} {f(y)}q{f(r.uniform(-10,10))} -26 {f(r.uniform(-20,20))} -46",4,"#0a1216") for x,y in[(r.uniform(240,1080),0) for _ in range(0)])+fogbank(IW,860,160,"#c9d4c0",0.6,21,12)
def c_empty():
    b=rect(0,0,IW,IH,"#0d1218")+"".join(rect(x,y,62,22,mix("#141c25","#1a2530",(x*7+y*3)%10/10),2) for y in range(0,900,28) for x in range(-40+(y//28%2)*33,1080,66)); X,Y=560,60; u,d=rad([(0,"#ffe9a8",1),(0.6,"#f4bb4e",1),(1,"#c9802a",1)],0.5,0.45,0.7)
    b+=glow(X+170,330,560,"#f4bb4e",0.35)+shp(rr(X-24,Y-24,428,628,4),"#d9cdb0",8)+d+rect(X,Y,380,580,u)+clip(rr(X,Y,380,580),em(silh(),X+196,Y+356,0.44))+line(f"M{X+190} {Y}V{Y+580}M{X} {Y+290}H{X+380}",14,"#d9cdb0")+line(rr(X,Y,380,580),7)
    b+="".join(line(f"M{X} {Y+20+i*34}H{X+380}",2.4,"#8a5a1e",0.35) for i in range(16)); hx,hy=X+122,Y+196; b+=circle(hx,hy,9,"#0d1218")+"".join(line(f"M{hx} {hy}l{f(q*math.cos(a))} {f(q*math.sin(a))}",2.6,"#fff8e0",0.95) for i in range(13) for a,q in [(i*TAU/13+0.2,36+(i*17)%40)])
    b+=em(gunman(),250,690,0.62)+shp(rr(X-60,Y+606,500,34,4),"#cbbf9f",8)
    return b
def silh(): return DA.silhouette_holmes("#2a1408")
def gunman():
    k="#05070b"; head=g(DA.face(k,"#000",hatch=False)+"".join(line(q,7,"#c9802a",0.75) for q in("M686 458L672 486L738 572L742 590L690 606L696 632L686 644L694 662L678 682L690 712",))+g(DA.path("M286 250C400 226 600 226 714 250C700 400 706 560 722 690C830 640 900 650 930 680C940 740 740 790 500 790C260 790 60 740 70 680C110 650 180 660 278 690C294 560 300 400 286 250Z",k),"translate(130 -60) rotate(-14 500 500) scale(0.72)"),"translate(100 250) scale(0.62)")
    return path("M-80 1100C-40 860 100 740 280 720L430 740C560 740 640 720 700 680L880 570L910 610L740 740C680 830 600 880 540 900L560 1100Z",k)+line("M280 722C120 740 0 840 -40 1000",6,"#c9802a",0.45)+head+line("M520 700L1060 400",24,k)+line("M540 676L1060 388",4,"#c9802a",0.85)+line("M800 548L870 610M600 672L640 760",18,k)
def c_dance():
    b=rect(0,0,IW,IH,"#2a3a34")+"".join(rect(i*108,0,108,900,["#4a5a48","#43523f","#516049","#3f4e3e"][i%4]) for i in range(10))+"".join(line(f"M{i*108} 0V900",6,"#1a241e") for i in range(11)); r=random.Random(9)
    b+="".join(line(f"M{f(x)} {f(y)}q6 60 -2 {f(r.uniform(60,160))}",3,"#26332a",0.7) for x,y in[(r.uniform(0,1080),r.uniform(0,780)) for _ in range(60)])+"".join(path(ell(x,y,12,20),"none","#26332a",3,0.8) for x,y in((160,640),(470,130),(820,560),(980,260)))+rect(0,70,IW,54,"#35443a")+rect(0,760,IW,54,"#35443a")+line(f"M0 70H{IW}M0 124H{IW}M0 760H{IW}M0 814H{IW}",5,"#1a241e")
    b+=glow(300,300,600,"#dfeedd",0.35)+dance("COME HERE",540,372,2.0,56,"#f4f0e0")+dance("AT ONCE",540,640,2.0,60,"#f4f0e0")+speckle(IW,IH,4,200,["#f4f0e0"],(0.8,2),(0.1,0.4))
    return b+g(DA.fig_holmes("#0a100d"),"translate(900 960) scale(8.6)",'opacity="0.6"')
CASES=[("a-study-in-scarlet","A Study in Scarlet","1887",c_scarlet,"A word on the wall, a ring on the floor","First appearance of Holmes and Watson, Beeton's Christmas Annual."),
("the-sign-of-the-four","The Sign of the Four","1890",c_four,"A steam launch chase down the Thames by searchlight","The second novel; the Agra treasure goes down the river."),
("a-scandal-in-bohemia","A Scandal in Bohemia","1891",c_scandal,"A cabinet portrait, a king's mask and a letter","Irene Adler outwits him; he keeps her photograph."),
("the-red-headed-league","The Red-Headed League","1891",c_red,"Red-headed men crowd the street under a closed notice","A bogus vacancy hides a tunnel into a bank."),
("the-five-orange-pips","The Five Orange Pips","1891",c_pips,"Five seeds, an envelope and a storm outside","A warning arrives by post; a ship is lost in the gales."),
("the-blue-carbuncle","The Blue Carbuncle","1892",c_carbuncle,"A Christmas goose, a battered hat and a blue stone","The Christmas case, ending in forgiveness."),
("the-speckled-band","The Speckled Band","1892",c_band,"The bell-rope that rings no bell","A locked room, a ventilator and a bed bolted to the floor."),
("silver-blaze","Silver Blaze","1892",c_blaze,"The racehorse at the stable door and the dog that did nothing","The clue is a silence."),
("the-final-problem","The Final Problem","1893",c_final,"Two men on the ledge above the Reichenbach Falls","Moriarty and Holmes; readers mourned."),
("the-hound-of-the-baskervilles","The Hound of the Baskervilles","1901-02",c_hound,"The hound above the fog on Dartmoor","Serialised August 1901 to April 1902."),
("the-empty-house","The Empty House","1903",c_empty,"A bust in the lit window, a rifle in the dark house opposite","Holmes returns, with a wax decoy."),
("the-dancing-men","The Dancing Men","1903",c_dance,"Chalk figures on the tool-house door","A cipher solved by counting letters. The figures here use this kit's own alphabet, not the one in the story.")]
def casebook(i): n,t_,y,fn,d,note=CASES[i]; return lambda: plate(i+1,t_,y,fn())
# =============== SCENES: desktop 1920 x 1080 (art right, form left) and mobile 1080 x 1920 (art top, form bottom) ===============
def vig(w,h,col,op,cx=0.5,cy=0.5,r=0.75): u,d=rad([(0,col,0),(0.6,col,op*0.25),(1,col,op)],cx,cy,r); return d+rect(0,0,w,h,u)
def side(w,h,d,col,op=0.7):
    """Quiet area for a form: left on desktop, bottom on mobile."""
    u,dd=lin([(0,col,op),(1,col,0)],0,0 if d else 1,1 if d else 0,0); return dd+(rect(0,0,w*0.62,h,u) if d else rect(0,h*0.46,w,h*0.54,u))
def s_baker(w,h,d):
    k=1.0 if d else 0.92; gy=h*0.80 if d else h*0.60; b=sky(w,h,[(0,"#1a2a30",1),(0.45,"#54685f",1),(0.75,"#a39a68",1),(1,"#a39a68",1)])
    b+=glow(w*0.72,gy-300*k,760*k,"#d9c47a",0.45)+skyline(w,gy-120*k,3,"#6f7f6c",1.5*k,None,w*(0.56 if d else 0.3))+fogbank(w,gy-250*k,240*k,"#b9ab74",0.55,3)+terrace(-30,w,gy-30*k,560*k,21,"#3e4f4c","#31403f","#e8c05c",0.22,1.35*k)+fogbank(w,gy-90*k,260*k,"#a8a075",0.5,5)
    X=w*0.63 if d else w*0.30; b+=terrace(X+80*k,w+300*k,gy,760*k,6,"#1c282b","#121a1d","#f4bb4e",0.34,1.9*k)+cobbles(0,w,gy,h,4,"#1b2526","#3c4a45","#d8b45a")+fogbank(w,gy+10*k,130*k,"#a8a075",0.42,8)
    b+=g(hansom("#0c1214"),f"translate({f(w*0.43 if d else w*0.62)} {f(gy+66*k)}) scale({f2(2.5*k)})")+em(DA.gaslamp(),X+30*k,gy-330*k,0.94*k)+glow(X+30*k,gy-560*k,520*k,"#ffd978",0.45)
    b+=fig(DA.fig_holmes("#0a0f12","#f4bb4e"),X+290*k,gy+150*k,430*k,True)+fig(DA.shade_man("#0a0f12","bowler","#f4bb4e"),X+440*k,gy+166*k,410*k,True)
    b+="".join(path(ell(X+q*k,gy+170*k,130*k,16*k),"#0a0f12",op=0.55) for q in(290,440)); return b+fogbank(w,h*(0.95 if d else 0.72),150*k,"#8f8d6c",0.35,14)+(rect(0,h*0.70,w,h*0.3,"#141c1d",0,0.6) if not d else "")+side(w,h,d,"#101a1d",0.85)+vig(w,h,"#0a1012",0.75,0.62 if d else 0.5,0.45 if d else 0.35)
def fire(x,y,s,seed=1):
    r=random.Random(seed); out=glow(x,y-60*s,330*s,"#ffb04a",0.75)
    for col,m in(("#d8531c",1.0),("#f59a2e",0.72),("#ffe38a",0.42)):
        for i in range(7): fx=x+(i-3)*34*s*m+r.uniform(-8,8)*s; fh=r.uniform(90,170)*s*m; ww=30*s*m; out+=path(f"M{f(fx)} {f(y)}C{f(fx-ww*1.4)} {f(y-fh*0.3)} {f(fx-ww*0.2)} {f(y-fh*0.6)} {f(fx+r.uniform(-14,14)*s)} {f(y-fh)}C{f(fx+ww*0.6)} {f(y-fh*0.6)} {f(fx+ww*1.4)} {f(y-fh*0.3)} {f(fx)} {f(y)}Z",col)
    return out
def fireplace(x,y,s):
    """Marble chimneypiece standing on y, centred on x, about 620 wide."""
    m,d=lin([(0,"#5a4a44",1),(1,"#332824",1)]); b=d+shp(rr(-300,-430,600,430,4),m,7)+shp("M-190 0V-250C-190 -330 190 -330 190 -250V0Z","#0b0807",7)+fire(0,-26,0.95,4)+"".join(line(f"M{q} 0V-60",9) for q in range(-150,151,50))+line("M-170 -58H170M-170 -26H170",9)+shp(rr(-350,-474,700,46,4),"#6d5a52",7)+"".join(shp(rr(q,-420,64,420,2),"#4a3c37",5)+line(f"M{q+32} -400V-20",3,"#80695f",0.8) for q in(-290,226))+shp(rr(-340,-2,680,22,4),"#6d5a52",6)
    return g(b,f"translate({f(x)} {f(y)}) scale({f2(s)})")
def armchair(col,dk,flip=False):
    b=shp("M-150 -30V0H-120V-30ZM120 -30V0H150V-30Z",WOOD_D,6)+shp("M-150 -210C-170 -430 -90 -470 0 -470C90 -470 170 -430 150 -210V-120H-150Z",col,8)+hat("M60 -466C120 -450 166 -400 150 -210V-120H90C110 -260 100 -400 60 -466Z",60,13,3.4,dk,0.9)+"".join(circle(x,y,7,dk) for x,y in((-60,-390),(0,-400),(60,-390),(-80,-310),(-28,-316),(28,-316),(80,-310)))+shp("M-130 -170H130V-90H-130Z",mix(col,"#ffffff",0.12),8)+shp("M-190 -240C-200 -290 -110 -290 -116 -230L-120 -24H-184ZM190 -240C200 -290 110 -290 116 -230L120 -24H184Z",col,8)+shp("M-122 -92H122V-26H-122Z",col,8)
    return g(b,"scale(-1 1)" if flip else "")
def bookcase(x,y,w,h,seed,k=1):
    r=random.Random(seed); out=rect(x,y,w,h,"#2a170d",0,1,f'stroke="{INK}" stroke-width="{7*k:.1f}"'); rows=max(2,int(h/(128*k))); H=h/rows
    for j in range(rows):
        q=x+10*k; yb=y+(j+1)*H-10*k; out+=rect(x,yb,w,10*k,"#5a3420")
        while q<x+w-30*k:
            ww=r.uniform(14,34)*k; hh=H*r.uniform(0.60,0.82); c=r.choice(["#7a2a22","#2f4a52","#3f5a3c","#8a6a34","#4a2f4a","#5a4433","#23303a"])
            if q+ww>x+w-8*k: break
            out+=rect(q,yb-hh,ww,hh,c,2,1,f'stroke="#140c07" stroke-width="{2*k:.1f}"')+(rect(q+3*k,yb-hh*0.82,ww-6*k,5*k,"#e0b85c",0,0.8)+rect(q+3*k,yb-hh*0.24,ww-6*k,4*k,"#e0b85c",0,0.7) if r.random()<0.7 else ""); q+=ww+1
    return out
def vr(x,y,s,col="#1a0f08"):
    """V.R. in bullet holes, the patriotic decoration of The Musgrave Ritual."""
    V=[(-70+i*7,-50+i*20) for i in range(6)]+[(-28+i*7,30-i*20) for i in range(5)]; R=[(30,-50+i*20) for i in range(6)]+[(48,-50),(66,-46),(76,-30),(66,-13),(48,-8),(56,12),(66,31),(76,50)]; return "".join(circle(x+a*s,y+b*s,5.4*s,col)+line(f"M{f(x+a*s-6*s)} {f(y+b*s-6*s)}l{f(3*s)} {f(3*s)}",1.6*s,"#d9b070",0.7) for a,b in V+R+[(4,52),(98,52)])
def s_room(w,h,d):
    k=1.0 if d else 0.94; fy=h*0.80 if d else h*0.58; b=wallpaper(w,fy,"#5a2a24","#6d352c",150*k)+rect(0,0,w,fy,"#1a0a08",0,0.28)+rect(0,fy-190*k,w,190*k,"#3a2114")+"".join(rect(x,fy-170*k,104*k,150*k,"none",4,1,f'stroke="#1f1009" stroke-width="{5*k:.1f}"') for x in [i*124*k+10 for i in range(int(w/(124*k))+1)])+rect(0,fy-200*k,w,14*k,"#5a3420")
    b+=rect(0,fy,w,h-fy,"#2a170d")+"".join(line(f"M0 {f(fy+q*k)}H{w}",3,"#140a05",0.8) for q in(44,100,170,254,350,470,600,760))
    X=w*0.71 if d else w*0.52; b+=glow(X,fy-120*k,900*k,"#ff9f3a",0.36)+bookcase(X-640*k,fy-660*k,250*k,650*k,3,k)+bookcase(X+390*k,fy-700*k,300*k,690*k,8,k)
    b+=vr(X-10*k,fy-650*k,1.15*k)+fireplace(X,fy,1.0*k)+em(DA.slipper(),X-240*k,fy-520*k,0.13*k)+em(DA.watch(4,0),X-20*k,fy-545*k,0.15*k)+em(DA.envelope(),X+120*k,fy-505*k,0.13*k,4)+line(f"M{f(X+124*k)} {f(fy-560*k)}L{f(X+118*k)} {f(fy-500*k)}",8*k,WOOD)+line(f"M{f(X+118*k)} {f(fy-506*k)}V{f(fy-486*k)}",5*k,STEEL_L)+em(DA.claypipe(),X+246*k,fy-505*k,0.13*k)
    rug=path(ell(X,fy+150*k,560*k,104*k),"#6b1f1a",INK,6)+line(ell(X,fy+150*k,520*k,90*k),6,"#d9a441",0.8)+line(ell(X,fy+150*k,470*k,76*k),3,"#d9a441",0.6)
    b+=rug+g(armchair("#2f4a42","#16241f"),f"translate({f(X-380*k)} {f(fy+190*k)}) scale({f2(1.05*k)})")+g(armchair("#7a3a24","#3f1a0e"),f"translate({f(X+390*k)} {f(fy+190*k)}) scale({f2(1.05*k)})")+em(DA.violin(),X-392*k,fy-70*k,0.36*k,20)+em(DA.doctorbag(),X+390*k,fy-14*k,0.20*k)+em(DA.newspaper(),X+120*k,fy+190*k,0.20*k,-70)
    if d: b+=g(clip(rr(0,0,330,520,4),sky(330,520,[(0,"#22343a",1),(1,"#8f9270",1)])+terrace(-10,340,520,300,5,"#3f4f4a","#33413d","#e8c05c",0.3,0.9)+fogbank(330,360,240,"#b5ab7c",0.5,3))+line(rr(0,0,330,520,4)+"M165 0V520M0 260H330",16,"#24140b"),"translate(140 150)")+"".join(path(f"M{x0} 90C{x0+s*70} 300 {x0+s*40} 640 {x0-s*20} 830H{x0-s*150}V90Z","#3f1a18",INK,6) for x0,s in((190,1),(420,-1)))+line("M30 92H580",14,BRASS_D)
    return b+side(w,h,d,"#140a07",0.82)+vig(w,h,"#0d0504",0.82,X/w,0.55 if d else 0.32)
def s_moor(w,h,d):
    k=1.0 if d else 0.9; X=w*0.68 if d else w*0.5; Y=h*0.60 if d else h*0.36; b=sky(w,h,[(0,"#0b141d",1),(0.45,"#2b4048",1),(0.7,"#7c8d78",1),(1,"#3a4a48",1)])+stars(w,h*0.4,90,4)+moon(X+30*k,Y-280*k,190*k,"#f2eccb",0.42)
    for i,(c,y) in enumerate((("#5f746c",40),("#435a57",110),("#2b4045",190))): b+=path(hills(w,Y+y*k,(46-6*i)*k,3+i*5,9,h+20),c)+(tor(w*0.40,Y+46*k,0.8*k,"#51665f","#435a57") if i==0 else "")+fogbank(w,Y+(y+56)*k,110*k,"#c4cfb8",0.5,20+i)
    L=([(X-520*k,h+20)] if d else [(-80,h+20),(-80,Y+640*k)])+[(X-420*k,Y+(330 if d else 420)*k),(X-260*k,Y+190*k),(X-60*k,Y+116*k),(X+190*k,Y+110*k),(X+380*k,Y+200*k),(X+640*k,Y+260*k),(w+80,Y+330*k),(w+80,h+20)]; b+=path("M"+smooth(L,False,1.0)[1:]+"Z","#0a1217")+tor(X+330*k,Y+206*k,1.0*k,"#0d171c","#1d2c31")
    r=random.Random(6); b+="".join(line(f"M{f(x)} {f(y)}q{f(r.uniform(-8,8))} {f(-22*k)} {f(r.uniform(-18,18)*k)} {f(-44*k)}",3.4*k,"#0a1217") for x,y in[(X+q*k,Y+(118+abs(q-60)*0.20)*k) for q in range(-300,420,17)])
    b+=em(DA.hound(),X+40*k,Y-60*k,0.62*k,-4)+fogbank(w,Y+400*k,240*k,"#aebba8",0.42,31)+(rect(0,h*0.72,w,h*0.3,"#0c1519",0,0.5) if not d else "")
    q=w*0.44 if d else w*0.17; b+=glow(q+22*k,Y+300*k,130*k,"#ffd978",0.75)+fig(DA.fig_holmes("#05090c","#f4bb4e",False),q,Y+400*k,170*k)+circle(q+22*k,Y+300*k,7*k,"#fff1b8"); return b+side(w,h,d,"#0a1217",0.7)+vig(w,h,"#060b0f",0.6,X/w,0.4)
def s_falls(w,h,d):
    k=1.0 if d else 0.95; X=w*0.70 if d else w*0.52; ly=h*0.56 if d else h*0.40; b=sky(w,h,[(0,"#3f6470",1),(0.6,"#8fb0b2",1),(1,"#b9cdc8",1)])+falls(w,h,X,430*k,7)+fogbank(w,h*(0.9 if d else 0.62),320*k,"#e8f1f0",0.6,3)
    r=random.Random(12)
    def cliff(P,c): return path("M"+"L".join(f"{f(a)} {f(b_)}" for a,b_ in P)+"Z",c)
    A=[(-10,-10),(X-250*k,-10)]; y=0
    while y<h: y+=r.uniform(60,120)*k; A.append((X-(270+r.uniform(-34,40)+120*y/h)*k,y))
    A+=[(-10,h+10)]; B=[(w+10,-10),(X+230*k,-10)]; y=0
    while y<ly-90*k: y+=r.uniform(60,110)*k; B.append((X+(250+r.uniform(-30,34))*k,min(y,ly-60*k)))
    B+=[(X+230*k,ly-12*k),(X-130*k,ly),(X-150*k,ly+22*k),(X+40*k,ly+56*k),(X+270*k,ly+90*k)]; y=ly+90*k
    while y<h: y+=r.uniform(70,120)*k; B.append((X+(290+r.uniform(-30,40))*k,y))
    B+=[(w+10,h+10)]; b+=cliff(A,"#1f3039")+cliff(B,"#17242b")
    for _ in range(int(w/9)):
        x,y=r.uniform(0,w),r.uniform(0,h)
        if x<X-(300+130*y/h)*k or (x>X+320*k): l=r.uniform(30,110)*k; b+=line(f"M{f(x)} {f(y)}l{f(-l*0.3)} {f(l)}l{f(l*0.2)} {f(l*0.3)}",3*k,r.choice(["#34484f","#0f1a20","#2a3d45"]),0.8)
    pine=lambda x,y,s:"".join(poly([(x-s*(30-i*6),y-i*24*s*0.9),(x+s*(30-i*6),y-i*24*s*0.9),(x,y-(i*24+44)*s*0.9)],"#101b1f") for i in range(5))
    b+="".join(pine(r.uniform(0,X-380*k),ly-r.uniform(40,320)*k,r.uniform(0.7,1.3)*k) for _ in range(9 if d else 4))+"".join(pine(X+(330+i*70)*k,ly-20*k-(i%3)*30*k,1.2*k) for i in range(9))
    b+=fig(struggle("#0a1115"),X+10*k,ly+6*k,215*k)+line(f"M{f(X+190*k)} {f(ly)}L{f(X+236*k)} {f(ly-190*k)}",8*k,"#0a1115")+em(DA.tophat(),X-150*k,ly+170*k,0.08*k,-30); return b+fogbank(w,h*(1.0 if d else 0.72),300*k,"#eef5f4",0.75,9)+side(w,h,d,"#13212a",0.72)+vig(w,h,"#0a1318",0.55,X/w,0.45)
def corkboard(w,h,k):
    r=random.Random(4); return rect(0,0,w,h,"#b98a56")+"".join(f'<ellipse cx="{f(r.uniform(0,w))}" cy="{f(r.uniform(0,h))}" rx="{f(r.uniform(2,9)*k)}" ry="{f(r.uniform(1.4,5)*k)}" fill="{r.choice(["#8f6236","#d9ae78","#74491f","#a87642"])}" opacity="{r.uniform(0.3,0.75):.2f}"/>' for _ in range(int(w*h/900)))
def _face(fn,bg): return lambda: rect(200,140,600,600,bg)+g(fn(),"translate(210 170) scale(0.58)")
def drop(b,x,y,s,r): return g(rect(-500*s+10,-500*s+14,0,0,"#000"),"")+em(b,x,y,s,r)
def s_board(w,h,d):
    k=1.0 if d else 0.86; b=corkboard(w,h,k); O=(w*0.40,h*0.02) if d else (w*0.0,h*0.02); P=lambda x,y:(O[0]+x*k,O[1]+y*k)
    I=[("a",(230,220),0.30,-5,DA.photo(_face(DA.watson,"#c4bda8"))),("b",(610,190),0.30,3,DA.photo(_face(DA.adventuress,"#d0c4b4"))),("c",(980,240),0.30,-3,DA.photo(_face(DA.noir,"#a9a596"))),("e",(610,560),0.36,-4,DA.newspaper),("f",(250,590),0.27,6,DA.print_card),("g",(985,600),0.27,-6,DA.scrap),("h",(300,900),0.26,-4,DA.index_card),("i",(660,900),0.22,5,DA.sticky),("j",(990,910),0.24,3,DA.photo(DA._alley))]
    b+=vig(w,h,"#3a2008",0.55); C={}
    for n,(x,y),s,r,fn in I: x,y=P(x,y); C[n]=(x,y); b+=g(rect(-400*s*k,-370*s*k,800*s*k,740*s*k,"#3a2008",10,0.28),f"translate({f(x+10*k)} {f(y+14*k)}) rotate({r})")+em(fn(),x,y,s*k,r)
    T=lambda s,x,y,z,c="#25406b",r=0: g(text(s,"hand",z*k,0,0,c),f"translate({f(P(x,y)[0])} {f(P(x,y)[1])}) rotate({r})")
    b+=T("where was he",985,586,40,r=-6)+T("at 9:40?",990,634,50,BLOOD,-6)+T("left boot only",300,900,40,r=-4)+T("no bark!",302,948,48,BLOOD,-4)+T("ask the",660,886,44,r=5)+T("housekeeper",656,926,35,r=5)
    pt=lambda n,dx=0,dy=-0.0: C[n]; pins=dict(a=(230,96),b=(612,68),c=(978,118),e=(612,404),f=(262,484),g=(976,488),h=(294,812),i=(668,812),j=(986,800)); S=[("a","e"),("b","e"),("c","e"),("e","f"),("e","g"),("g","c"),("e","i"),("h","f"),("i","j")]
    for p_,q in S: a,c=P(*pins[p_]),P(*pins[q]); m=((a[0]+c[0])/2,(a[1]+c[1])/2+16*k); q_=f"M{f(a[0])} {f(a[1])}Q{f(m[0])} {f(m[1])} {f(c[0])} {f(c[1])}"; b+=g(line(q_,5*k,"#3a2008",0.35),f"translate({f(5*k)} {f(9*k)})")+line(q_,5.4*k,"#a31f17")+line(q_,2*k,"#e0584c",0.8)
    for n,(x,y) in pins.items(): x,y=P(x,y); b+=circle(x+5*k,y+8*k,13*k,"#3a2008",0.4)+circle(x,y,14*k,"#c23a2e" if n!="e" else "#d9a441",1,f'stroke="{INK}" stroke-width="{3*k:.1f}"')+circle(x-4*k,y-5*k,4*k,"#ffffff",0.8)
    if d: b+=line(f"M-20 {h*0.2}Q{w*0.18} {h*0.24} {P(230,96)[0]} {P(230,96)[1]}",5,"#a31f17")+line(f"M-20 {h*0.86}Q{w*0.2} {h*0.92} {P(294,812)[0]} {P(294,812)[1]}",5,"#a31f17")
    return b+side(w,h,d,"#2a1608",0.62)
def blinds(w,h,x,y,W,H,n,col,op,skew=0.12): return "".join(poly([(x+i*0,y+i*H/n),(x+W,y+i*H/n+W*skew),(x+W,y+i*H/n+W*skew+H/n*0.56),(x,y+i*H/n+H/n*0.56)],col,op) for i in range(n))
def s_office(w,h,d):
    k=1.0 if d else 0.92; X=w*0.70 if d else w*0.5; dy=h*0.78 if d else h*0.56; b=sky(w,h,[(0,"#12161f",1),(1,"#1f2531",1)]); W,H=640*k,520*k; wx,wy=X-W/2,dy-700*k
    city=sky(W,H,[(0,"#22304a",1),(1,"#6b5a6a",1)])+skyline(W,H,14,"#171d2b",1.7*k)+"".join(rect(q,z,7*k,10*k,"#f4bb4e",0,0.85) for q,z in[(random.Random(i).uniform(0,W),random.Random(i+99).uniform(H*0.55,H)) for i in range(70)])+glow(W*0.24,H*0.3,120*k,"#f05a5a",0.6)+g(line(rr(-66,-150,132,300,10),6,"#ff7a6a")+"".join(text(c,"deco",62,0,-92+i*56,"#ffb0a0") for i,c in enumerate("HOTEL")),f"translate({f(W*0.24)} {f(H*0.42)}) scale({f2(k*0.9)})")
    b+=g(clip(rr(0,0,W,H),city+rain(W,H,4,60,"#c9d8f0",0.12,(20,60),(0.15,0.4))),f"translate({f(wx)} {f(wy)})")+fig(DA.shade_man("#07090e","fedora","#ff9a7a"),X+110*k,dy+30*k,620*k,True)
    b+="".join(rect(wx-10*k,wy+i*40*k,W+20*k,8*k,"#0d1119",0,0.9) for i in range(int(H/(40*k))+1))+line(f"M{f(wx+120*k)} {f(wy)}V{f(wy+H)}M{f(wx+W-120*k)} {f(wy)}V{f(wy+H)}",3*k,"#0d1119")+line(rr(wx-14*k,wy-14*k,W+28*k,H+28*k),20*k,"#0a0d14")
    b+=blinds(w,h,-20,h*0.10 if d else h*0.62,w*0.42 if d else w+40,h*0.55 if d else h*0.26,9,"#f0a860",0.13,-0.14)
    b+=rect(0,dy,w,h-dy,"#0b0d13")+shp(f"M{f(X-560*k)} {f(dy+10*k)}H{f(X+560*k)}L{f(X+600*k)} {f(dy+70*k)}H{f(X-600*k)}Z","#4a2a18",7*k)+shp(f"M{f(X-570*k)} {f(dy+70*k)}H{f(X+570*k)}V{f(dy+420*k)}H{f(X-570*k)}Z","#2c180e",7*k)+"".join(shp(rr(X+q*k,dy+z*k,240*k,80*k,4),"#3a2114",5*k)+rect(X+(q+96)*k,dy+(z+34)*k,48*k,10*k,BRASS) for q in(-540,300) for z in(96,196))
    b+=em(DA.desklamp(),X-330*k,dy-128*k,0.42*k)+em(DA.telephone(),X+400*k,dy-130*k,0.38*k,0,True)+em(DA.typewriter(),X+10*k,dy-70*k,0.27*k)+em(DA.coffee(),X-90*k-90*k,dy+6*k,0.11*k)
    return b+side(w,h,d,"#0a0d14",0.55)+vig(w,h,"#05070b",0.7,X/w,0.45 if d else 0.3)
def s_alley(w,h,d):
    k=1.0 if d else 0.92; X=w*0.72 if d else w*0.54; gy=h*0.74 if d else h*0.52; b=sky(w,h,[(0,"#0d1420",1),(0.6,"#2a3444",1),(1,"#3a4454",1)])+skyline(w,gy,8,"#1a2331",2.6*k)+fogbank(w,gy-120*k,240*k,"#6f7c92",0.35,3)
    b+=glow(X-20*k,gy-300*k,680*k,"#ffcf7a",0.34)
    def brick(x0,x1,y1,c1,c2,sd): r=random.Random(sd); i=uid(); return rect(x0,0,x1-x0,y1,c1)+"".join(rect(x0+q*58*k+(j%2)*29*k,j*24*k,54*k,20*k,c2,2,round(r.uniform(0.2,0.9),2)) for j in range(int(y1/(24*k))+1) for q in range(-1,int((x1-x0)/(58*k))+1) if r.random()<0.55 and x0<=x0+q*58*k+(j%2)*29*k and x0+q*58*k+(j%2)*29*k+54*k<=x1)
    b+=brick(X+260*k,w+10,gy,"#151a24","#212937",3)+(brick(0,w*0.30,gy,"#10151e","#18202c",5) if d else "")
    b+="".join(rect(X+330*k+i*150*k,gy-(620-j*200)*k,90*k,130*k,"#0a0e15" if (i+j)%3 else "#e8b45a",0,1,f'stroke="#05070b" stroke-width="{7*k:.1f}"') for i in range(4) for j in range(3))
    b+=g(line(rr(-54,-200,108,400,12),7,"#ff5a5a")+line(rr(-54,-200,108,400,12),3,"#ffd0c8")+"".join(text(c,"deco",74,0,-120+i*70,"#ff8a80") for i,c in enumerate("DINER")),f"translate({f(X+300*k)} {f(gy-520*k)}) scale({f2(k)})")+glow(X+300*k,gy-520*k,330*k,"#ff5a5a",0.4)
    b+=rect(0,gy,w,h-gy,"#10161f")+water(w,gy,h-gy,5,["#2f3a4c","#1a2230","#46546a"],110); u,dd=lin([(0,"#ffcf7a",0.55),(1,"#ffcf7a",0)]); b+=dd+path(f"M{f(X-60*k)} {f(gy+10*k)}H{f(X+20*k)}L{f(X+60*k)} {f(gy+330*k)}H{f(X-110*k)}Z",u)
    u,dd=lin([(0,"#ff5a5a",0.4),(1,"#ff5a5a",0)]); b+=dd+rect(X+250*k,gy+8*k,100*k,260*k,u)
    b+=em(DA.gaslamp(),X-20*k,gy-300*k,0.80*k)+path(f"M{f(X-150*k)} {f(gy+34*k)}L{f(X-620*k)} {f(gy+250*k)}L{f(X-420*k)} {f(gy+300*k)}L{f(X-110*k)} {f(gy+40*k)}Z","#05070b",op=0.7)+fig(DA.shade_man("#070a10","fedora","#ffcf7a"),X-130*k,gy+44*k,440*k)+rain(w,h,9,260,"#cfdcec",0.16,(40,110),(0.12,0.42),2.2*k)
    return b+side(w,h,d,"#0a0e16",0.66)+vig(w,h,"#04060a",0.6,X/w,0.45 if d else 0.3)
def leather(w,h,c1,c2,seed): u,d=rad([(0,c1,1),(1,c2,1)],0.6,0.45,0.8); return d+rect(0,0,w,h,u)+speckle(w,h,seed,int(w*h/3000),["#000000","#ffffff"],(0.8,2.2),(0.03,0.10))
def s_lens(w,h,d):
    k=1.0 if d else 0.96; X=w*0.72 if d else w*0.5; Y=h*0.47 if d else h*0.33; b=leather(w,h,"#1d3a34","#0a1714",3)+print_("whorl",X,Y,1500*k,"#7fa89a",0.20)+(print_("arch",w*0.16,h*0.82,560,"#7fa89a",0.10,-20)+print_("loop",w*0.36,h*0.15,420,"#7fa89a",0.09,30) if d else print_("loop",w*0.2,h*0.86,620,"#7fa89a",0.09,-20))
    R=330*k; i=uid(); s=R*2/572; L=f'<defs><clipPath id="{i}"><circle cx="{f(X)}" cy="{f(Y)}" r="{f(R)}"/></clipPath></defs><g clip-path="url(#{i})">'+rect(X-R,Y-R,2*R,2*R,"#e9dcb8")+glow(X-60*k,Y-80*k,R*1.3,"#ffffff",0.6)+print_("whorl",X,Y+40*k,2300*k,"#1b2b28",0.95)+line(ell(X+6*k,Y-10*k,60*k,60*k),7*k,BLOOD)+line(f"M{f(X+50*k)} {f(Y-56*k)}L{f(X+140*k)} {f(Y-150*k)}H{f(X+230*k)}",6*k,BLOOD)+"".join(circle(X+a*k,Y+c*k,11*k,"none",1,f'stroke="{BLOOD}" stroke-width="{5*k:.1f}"') for a,c in((-160,80),(120,120),(-110,-150)))+'</g>'
    return b+g(rect(0,0,0,0,"#000"),"")+glow(X+40*k,Y+60*k,R*1.9,"#000000",0.55)+L+g(magnifier_ring(),f"translate({f(X)} {f(Y)}) scale({f2(s)}) translate(-385 -385)")+side(w,h,d,"#0a1714",0.45)
def magnifier_ring(): return DA.magnifier(True)
def s_thames(w,h,d):
    k=1.0 if d else 0.92; X=w*0.70 if d else w*0.5; hy=h*0.58 if d else h*0.42; b=sky(w,h,[(0,"#0e1a2a",1),(0.4,"#24405a",1),(0.58,"#6f8a94",1),(1,"#6f8a94",1)])+stars(w,h*0.3,80,7)+moon(X-190*k,hy-340*k,80*k)+fogbank(w,hy-90*k,170*k,"#a9b8b4",0.45,4)+skyline(w,hy,17,"#2c4656",1.5*k,X+120*k,None)+fogbank(w,hy-20*k,90*k,"#8fa6a8",0.5,6)+skyline(w,hy+4,23,"#1a2f3d",0.9*k)
    b+="".join(rect(x,y,5*k,8*k,"#f4bb4e",0,0.9) for x,y in[(random.Random(i).uniform(0,w),hy-random.Random(i+50).uniform(8,60)*k) for i in range(80)])+rect(0,hy,w,h-hy,"#122532")+water(w,hy,h-hy,3,["#2f5064","#0c1a26","#5f8496"],150)+"".join(line(f"M{f(X-190*k+random.Random(i).uniform(-1,1)*(20+i*3)*k)} {f(hy+(12+i*13)*k)}h{f((30+i*2)*k)}",4*k,"#e9e2c0",round(0.8-i*0.03,2)) for i in range(24))
    bridge=path("M-900 -120Q0 -190 900 -120V-86Q0 -150 -900 -86Z","#0d1a24")+"".join(rect(x-26,-140,52,170,"#0d1a24")+path(f"M{x-150} 20C{x-140} -80 {x-90} -110 {x} -118","none","#0d1a24",16) for x in(-640,-320,0,320,640))+"".join(circle(x,-176+abs(x)*0.055,6,"#ffe9a8")+line(f"M{x} {-170+abs(x)*0.055:.0f}V{-134+abs(x)*0.05:.0f}",3,"#0d1a24")+glow(x,-176+abs(x)*0.055,40,"#ffd978",0.7) for x in range(-800,801,160)); b+=g(bridge,f"translate({f(X)} {f(hy+60*k)}) scale({f2(k*1.05)})")
    b+=g(launch("#070d13"),f"translate({f(X+100*k)} {f(hy+300*k)}) scale({f2(1.35*k)})")+water(w,hy+290*k,130*k,12,["#5f8496","#2f5064"],40)+"".join(glow(X+(150-i*34-i*i*2.0)*k,hy+(70-i*15)*k,(40+i*15)*k,"#070d13",0.75-i*0.05) for i in range(11))
    return b+side(w,h,d,"#0a141e",0.66)+vig(w,h,"#050a10",0.55,X/w,0.45)
def s_train(w,h,d):
    k=1.0 if d else 0.80; gy=h*0.72 if d else h*0.50; b=sky(w,h,[(0,"#0f1b33",1),(0.6,"#33527a",1),(1,"#7f9cb8",1)])+stars(w,h*0.4,130,5)+moon(w*(0.80 if d else 0.72),h*(0.19 if d else 0.12),66*k)
    r=random.Random(9)
    for i,(c,y,a) in enumerate((("#4a6a90",-260,90),("#2f4a6d",-150,60))): P=[(x,gy+(y+r.uniform(-a,a))*k) for x in range(-60,int(w)+200,int(150*k))]; b+="".join(poly([(x0-10,gy+10),(x0-10,y0+40*k),((x0+x1)/2,min(y0,y1)-60*k),(x1+10,y1+40*k),(x1+10,gy+10)],c)+poly([((x0+x1)/2,min(y0,y1)-60*k),((x0+x1)/2-34*k,min(y0,y1)-16*k),((x0+x1)/2-6*k,min(y0,y1)-26*k),((x0+x1)/2+30*k,min(y0,y1)-12*k)],"#dfe9f2",0.8) for (x0,y0),(x1,y1) in zip(P,P[1:]))
    b+=path(hills(w,gy-30*k,14*k,5,8,h+20),"#c4d5e4")+"".join(poly([(x-z*0.32,y),(x+z*0.32,y),(x,y-z)],"#1a2c44")+poly([(x-z*0.18,y-z*0.5),(x+z*0.18,y-z*0.5),(x,y-z)],"#e6eff6",0.7) for x,y,z in[(r.uniform(0,w),gy+r.uniform(-30,6)*k,r.uniform(50,130)*k) for _ in range(46)])
    car=lambda L:rect(0,-150,L,120,"#17233f",10,1,f'stroke="{INK}" stroke-width="5"')+rect(0,-150,L,22,"#d9a441",8)+rect(8,-60,L-16,6,"#d9a441")+"".join(rect(x,-116,44,46,"#ffdf90",5,1,f'stroke="{INK}" stroke-width="4"') for x in range(26,int(L)-50,64))+"".join(circle(x,-20,19,"#0b1120",1,'stroke="#59657c" stroke-width="5"') for x in(44,92,L-92,L-44))+rect(0,-32,L,10,"#0b1120")
    eng=rect(-30,-150,150,120,"#17233f",6,1,f'stroke="{INK}" stroke-width="5"')+rect(-44,-168,176,20,"#0b1120",6)+rect(0,-132,60,50,"#ffdf90",4)+shp(rr(118,-126,250,86,18),"#1f2f55",5)+shp("M300 -126L292 -196H346L336 -126Z","#0b1120",5)+circle(210,-130,22,"#d9a441",1,f'stroke="{INK}" stroke-width="5"')+circle(366,-84,42,"#0b1120",1,f'stroke="{INK}" stroke-width="5"')+circle(384,-92,13,"#fff6d2")+poly([(350,-40),(430,0),(340,0)],"#0b1120")+"".join(circle(x,-24,28,"#0b1120",1,'stroke="#93271f" stroke-width="7"') for x in(20,96,180,250))+circle(320,-14,16,"#0b1120",1,'stroke="#59657c" stroke-width="5"')+line("M20 -20H250",6,STEEL)
    ex=(w*0.66 if d else w*0.50); b+=rect(0,gy-4*k,w,16*k,"#59708c")+"".join(g(car(360),f"translate({f(ex-(420+i*372)*k*1.25)} {f(gy)}) scale({f2(1.25*k)})") for i in range(5))+g(eng,f"translate({f(ex)} {f(gy)}) scale({f2(1.25*k)})"); u,dd=lin([(0,"#fff1b8",0.8),(1,"#fff1b8",0)],0,0,1,0); q=(ex+490*k,gy-115*k); b+=dd+poly([q,(q[0]+500*k,q[1]-90*k),(q[0]+500*k,q[1]+130*k)],u)
    b+="".join(glow(ex+(400-i*62-i*i*3.4)*k,gy-(280+i*17+(i%3)*12)*k,(46+i*13)*k,"#e9f0f6",0.8-i*0.045) for i in range(15))+path(hills(w,gy+34*k,10*k,8,9,h+20),"#e9f1f7")+path(hills(w,gy+150*k,26*k,15,7,h+20),"#cfdeea")+fig(DA.shade_man("#0f1a2c","top"),w*(0.90 if d else 0.86),gy+190*k,150*k,True)+boots_line(w*(0.90 if d else 0.86),gy+190*k,k)
    return b+"".join(circle(r.uniform(0,w),r.uniform(0,h),r.uniform(1.6,5)*k,"#ffffff",round(r.uniform(0.4,0.95),2)) for _ in range(int(w*h/9000)))+side(w,h,d,"#0f1b33",0.6)
def boots_line(x,y,k): return "".join(path(ell(x+(26+i*30)*k,y+(6+i*7+(i%2)*9)*k,8*k,4*k),"#8fa9c2") for i in range(8))
def s_desk(w,h,d):
    k=1.0 if d else 0.90; X=w*0.70 if d else w*0.5; Y=h*0.5 if d else h*0.33; r=random.Random(2); b=rect(0,0,w,h,"#5a3218")+"".join(rect(0,i*150*k,w,150*k,["#5f351a","#542d15","#643a1e"][i%3])+line(f"M0 {f(i*150*k)}H{w}",5*k,"#2a1408")+"".join(line(f"M{f(x)} {f(i*150*k+y)}q{f(l*0.5)} {f(r.uniform(-9,9)*k)} {f(l)} 0",2.2*k,"#3a1c0b",0.55) for x,y,l in[(r.uniform(-100,w),r.uniform(16,134)*k,r.uniform(120,460)*k) for _ in range(16)]) for i in range(int(h/(150*k))+1))
    b+=glow(X-120*k,Y-80*k,1000*k,"#ffcf8a",0.30); sh=lambda x,y,W,H,a:g(rect(-W/2,-H/2,W,H,"#1a0b04",12,0.4),f"translate({f(X+x*k+12*k)} {f(Y+y*k+18*k)}) scale({f2(k)}) rotate({a})"); E_=lambda fn,x,y,s,a: em(fn,X+x*k,Y+y*k,s*k,a)
    b+=sh(20,10,760,560,-6)+g(citymap(760,560),f"translate({f(X+20*k)} {f(Y+10*k)}) rotate(-6) scale({f2(k)}) translate(-380 -280)")+sh(-330,-250,250,330,-14)+E_(DA.casefile(),-330,-260,0.42,-14)+sh(350,-250,190,260,10)+E_(DA.photo(_face(DA.adventuress,"#d0c4b4"))(),350,-260,0.34,10)+E_(DA.telegram(),340,250,0.36,-9)+E_(DA.notebook(),-370,230,0.40,12)+E_(DA.magnifier(),60,30,0.50,8)+E_(DA.calabash(),-60,330,0.34,-10)+E_(DA.watch(),250,30,0.24,18)+E_(DA.key(),-190,20,0.20,30)+E_(DA.matchbox(),130,-330,0.22,6)
    return b+side(w,h,d,"#1f0e05",0.62)+vig(w,h,"#150802",0.7,X/w,Y/h)
def citymap(w,h):
    r=random.Random(12); b=rect(0,0,w,h,"#ead9b0",0,1,f'stroke="{INK}" stroke-width="6"'); b+=line("M-10 420C120 380 200 470 330 440S520 330 640 370S740 330 780 340",54,"#9fbcc0")+line("M-10 420C120 380 200 470 330 440S520 330 640 370S740 330 780 340",46,"#b7d0d0"); S=""
    for i in range(16): x=r.uniform(-60,w); S+=f"M{f(x)} 0L{f(x+r.uniform(-120,160))} {h}"
    for i in range(12): y=r.uniform(-20,h); S+=f"M0 {f(y)}L{w} {f(y+r.uniform(-100,100))}"
    b+=line(S,9,"#a8905e")+line(S,6,"#f8efd6")+"".join(rect(x,y,q,z,c,3,0.8) for x,y,q,z,c in((90,70,120,84,"#a9bf8a"),(520,90,140,70,"#a9bf8a"),(300,220,60,50,"#c98f7a"),(430,180,40,60,"#c98f7a"),(160,260,50,50,"#c98f7a")))+"".join(line(f"M{f(x)} 0V{h}",2,"#c9b27c",0.8) for x in(w/4,w/2,3*w/4))+line(f"M0 {h/2}H{w}",2,"#c9b27c",0.8)
    return clip(f"M0 0H{w}V{h}H0Z",b)+line("M180 150L300 240L470 210L600 130",5,BLOOD,1,'stroke-dasharray="14 12"')+"".join(circle(x,y,9,BLOOD,1,f'stroke="{INK}" stroke-width="3"') for x,y in((180,150),(300,240),(470,210)))+line("M584 114L616 146M616 114L584 146",9,BLOOD)+line(ell(600,130,34,34),5,BLOOD)
def s_trail(w,h,d):
    k=1.0 if d else 0.94; X=w*0.76 if d else w*0.64; hy=h*0.44 if d else h*0.24; b=sky(w,h,[(0,"#101b34",1),(0.42 if d else 0.24,"#46628c",1),(1,"#46628c",1)])+stars(w,hy*0.9,120,9)+path(hills(w,hy-40*k,30*k,8,8,h+20),"#2c4263"); r=random.Random(7)
    b+="".join(poly([(x-z*0.3,y),(x+z*0.3,y),(x,y-z)],"#16263f") for x,y,z in[(r.uniform(0,w),hy+r.uniform(-14,14)*k,r.uniform(60,150)*k) for _ in range(60)])+path(hills(w,hy+16*k,14*k,4,8,h+20),"#d9e6f2"); u,dd=lin([(0,"#d9e6f2",1),(1,"#7f9cc4",1)]); b+=dd+rect(0,hy+60*k,w,h,u)
    cx,cy=X+60*k,hy+70*k; b+=glow(cx,cy-60*k,330*k,"#ffcf7a",0.55)+g(shp("M-150 0V-120L0 -210L150 -120V0Z","#2a2330",6)+shp("M-176 -110L0 -222L176 -110L150 -96L0 -190L-150 -96Z","#eef4fa",6)+shp(rr(70,-226,34,70,2),"#2a2330",6)+rect(-108,-90,54,50,"#ffdf90",0,1,f'stroke="{INK}" stroke-width="6"')+rect(54,-90,54,50,"#ffdf90",0,1,f'stroke="{INK}" stroke-width="6"')+rect(-26,-86,52,86,"#ffdf90",0,1,f'stroke="{INK}" stroke-width="6"')+path("M-26 0L-60 120H90L26 0Z","#ffdf90",op=0.45),f"translate({f(cx)} {f(cy)}) scale({f2(k)})")
    n=17; (x0,y0),(x1,y1)=((cx,cy+60*k),(w*0.50,h*1.02)) if d else ((cx,cy+60*k),(w*0.36,h*0.66))
    for i in range(n):
        t=i/(n-1); q=t**1.55; x=lerp(x0,x1,q)+math.sin(q*5)*70*k*(0.3+t); y=lerp(y0,y1,q); s=lerp(0.02,0.155 if d else 0.13,q)*k; a=200+math.cos(q*5)*14; sd=1 if i%2 else -1; b+=f'<g transform="translate({f(x+sd*300*s)} {f(y)}) scale(1 0.62)">'+g(boot(0,0,s*1.5,i%2==1,"#ffffff",0.55),f"translate({f(4*k*q)} {f(6*k*q)}) rotate({f(a+180)})")+g(boot(0,0,s*1.5,i%2==1,"#44608c",0.95),f"rotate({f(a+180)})")+"</g>"
    b+=fig(DA.fig_holmes("#101a30","#ffcf7a"),w*(0.90 if d else 0.80),h*(0.93 if d else 0.56),330*k,True)
    return b+"".join(circle(r.uniform(0,w),r.uniform(0,h),r.uniform(1.4,4.6)*k,"#ffffff",round(r.uniform(0.35,0.9),2)) for _ in range(int(w*h/11000)))+side(w,h,d,"#14213c",0.72)
SCENES=[("baker-street-fog","Baker Street in yellow fog: a hansom cab, a gas lamp and two walkers",s_baker),("the-sitting-room","The sitting room by firelight, with violin, slipper and V.R. in bullet holes",s_room),("the-moor","The hound on the tor, a lantern far below",s_moor),("reichenbach","Two figures on the ledge beside the falls",s_falls),("evidence-board","Photographs, notes and red string on cork",s_board),("the-office","A private eye's office after midnight: blinds, neon and a green lamp",s_office),("rain-alley","A wet street, a red diner sign and a long shadow",s_alley),("under-the-lens","A fingerprint under the magnifying glass",s_lens),("thames-by-night","A steam launch under the bridge, St Paul's behind",s_thames),("night-express","A lit train in the snow and one passenger who got off",s_train),("the-desk","The detective's desk from above: map, photograph, telegram, lens",s_desk),("the-trail","Footprints in snow, leading one way",s_trail)]
# =============== POSTERS, 1200 x 1700 ===============
PW,PH=1200,1700
def credit(s,y,col): return text(s,"fellr",34,PW/2,y,col,0.03)
def p_observe():
    b=rect(0,0,PW,PH,"#efe3c6")+speckle(PW,PH,3,260,["#8a6b3c"],(0.8,2.6),(0.06,0.24))+text("YOU SEE,","slab",186,600,262,INK,0.02,maxw=1000); X,Y=600,800
    E="M150 800C330 560 480 500 600 500C720 500 870 560 1050 800C870 1030 730 1090 600 1090C470 1090 330 1030 150 800Z"; b+=path(E,"#ffffff",INK,18)+clip(E,circle(X,Y-10,262,"#2f6b6a")+print_("whorl",X,Y+10,640,"#0f2f30")+circle(X,Y-10,262,"none",1,f'stroke="{INK}" stroke-width="16"')+circle(X,Y-10,84,INK)+circle(X+62,Y-90,34,"#ffffff")+path("M100 800C330 520 480 470 600 470C720 470 870 520 1100 800V400H100Z",INK,op=0.16))
    b+="".join(line(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}",17) for x0,y0,x1,y1 in((250,672,190,590),(360,584,316,488),(478,526,456,418),(600,504,600,390),(722,526,744,418),(840,584,884,488),(950,672,1010,590)))
    return b+text("BUT YOU DO","slab",150,600,1290,BLOOD,0.02,maxw=1000)+text("NOT OBSERVE.","slab",150,600,1450,BLOOD,0.02,maxw=1000)+credit("Sherlock Holmes, A Scandal in Bohemia, 1891",1580,INK)+line("M100 1510H1100",6)
def p_impossible():
    b=rect(0,0,PW,PH,"#1c2834"); r=random.Random(3)
    for j in range(3):
        for i in range(4):
            x,y=90+i*265,110+j*345; go=(i,j)==(2,1)
            if go: b+=glow(x+110,y+160,330,"#ffd978",0.85)+rect(x,y,220,310,"#fff1b8",0,1,f'stroke="{INK}" stroke-width="8"')+shp(f"M{x} {y}L{x-70} {y+34}V{y+352}L{x} {y+310}Z",BLOOD,8)+circle(x-54,y+196,8,BRASS)+poly([(x,y+310),(x+220,y+310),(x+330,y+440),(x-50,y+440)],"#fff1b8",0.35)+fig(DA.fig_holmes("#1c2834"),x+120,y+306,220)
            else: b+=rect(x,y,220,310,"#33465a",0,1,f'stroke="{INK}" stroke-width="8"')+"".join(rect(x+20+a*96,y+22+c*142,82,120,"#2a3a4b",0,1,f'stroke="{INK}" stroke-width="4"') for a in(0,1) for c in(0,1))+circle(x+200,y+168,8,BRASS)+line(f"M{f(x+30+r.uniform(-8,8))} {f(y+50+r.uniform(-10,10))}L{f(x+196)} {f(y+262+r.uniform(-10,10))}M{f(x+196+r.uniform(-8,8))} {f(y+44)}L{f(x+28)} {f(y+268+r.uniform(-10,10))}",13,"#e8e2d0",0.85)
    b+=text("ELIMINATE","fat",150,600,1300,CREAM,0.02,maxw=1010)+text("THE IMPOSSIBLE","fat",104,600,1412,GAS,0.02,maxw=1010); s,_=wraptext("Whatever remains, however improbable, must be the truth.","felli",50,600,1494,CREAM,800); return b+s+credit("after The Sign of the Four, 1890",1628,FOG)
def p_data():
    b=rect(0,0,PW,PH,"#ecdfc3")+speckle(PW,PH,5,240,["#8a6b3c"],(0.8,2.4),(0.06,0.2)); r=random.Random(8); B=""
    for j in range(13):
        for i in range(-1,8):
            if j*0.55+r.random()*1.4>7.4-abs(i-3)*0.1: continue
            x=i*176+(j%2)*88; y=1010-j*84; miss=(j>6 and r.random()<0.10+(j-6)*0.13)
            B+=rect(x,y,166,74,"none",3,1,f'stroke="{INK}" stroke-width="4" stroke-dasharray="12 9" opacity="0.6"') if miss else rect(x,y,166,74,r.choice(["#b8301f","#a82818","#c43a26"]),3)+line(f"M{x+12} {y+60}H{x+150}",3,"#7a1a10",0.7)
    b+=g(B,"rotate(-12 600 700)")+poly([(0,1080),(1200,826),(1200,1700),(0,1700)],INK)+g("".join(text("DATA!","slab",z,600,yy,c,0.02,maxw=1040) for z,yy,c in((250,1130,"#ecdfc3"),))+text("DATA! DATA!","slab",146,600,1290,"#d9432f",0.02,maxw=1040),"rotate(-12 600 1200)")
    return b+circle(1010,210,120,INK)+circle(1010,210,70,"#ecdfc3")+rect(990,320,40,190,INK,8,1,'transform="rotate(-40 1010 210)"')+text("I CAN'T MAKE BRICKS","sans",74,600,1500,"#ecdfc3",0.02,maxw=1000)+text("WITHOUT CLAY","sans",74,600,1590,"#ecdfc3",0.02,maxw=1000)+text("Holmes, The Copper Beeches, 1892","fellr",30,600,1652,"#cbbf9f",0.03)
def sleepdog(c="#0c1522",rim="#a9c4e0"):
    d="M-330 40C-360 -60 -290 -170 -130 -190C20 -206 190 -180 270 -90C330 -30 330 40 290 60H-300C-320 60 -326 54 -330 40Z"; hd="M-300 60C-390 60 -430 30 -420 -4C-410 -40 -350 -50 -320 -70C-290 -110 -220 -120 -180 -80C-150 -50 -150 20 -190 60Z"
    return path(d,c)+path("M270 -20C350 -10 350 60 260 62H60C120 40 200 40 250 20Z",c)+path(hd,c,rim,5)+path("M-250 -92C-200 -110 -150 -70 -156 -10C-160 20 -200 20 -214 -6C-226 -34 -244 -60 -250 -92Z","#050a12",rim,4)+line("M-352 0q16 10 34 2",6,rim)+circle(-416,8,11,"#050a12")+line("M-130 -190C20 -206 190 -180 270 -90C300 -60 312 -30 312 0",6,rim,0.8)+line("M60 60C70 0 140 -40 210 -30",5,rim,0.4)
def p_dog():
    b=sky(PW,PH,[(0,"#0d1830",1),(0.7,"#2b4a78",1),(1,"#1a2d4d",1)])+stars(PW,900,170,6)+moon(840,360,150,"#f2eccb",0.4)+path(hills(PW,1080,30,5),"#15253f")+g("".join(rect(x,900,150,180,"#0f1b30") for x in(80,230))+poly([(60,900),(230,780),(400,900)],"#0f1b30")+rect(150,970,80,110,"#070d18")+rect(270,940,50,50,"#070d18"),"")+rect(0,1150,PW,PH,"#0c1628")
    b+=g(sleepdog(),"translate(640 1130) scale(1.18)")+"".join(text("z","fellr",z*1.2,x,y,"#cfdcee",extra=f'opacity="{o}"') for z,x,y,o in((60,216,1000,0.9),(84,250,920,0.7),(116,300,820,0.5)))
    s,_=wraptext("The dog did nothing in the night-time.","fell",112,600,1332,"#f0e6cf",1040,1.05); return b+s+text("That was the curious incident.","felli",56,600,1566,GAS)+credit("Silver Blaze, 1892",1634,"#8fa9c9")
def p_afoot():
    b=rect(0,0,PW,PH,"#d9a441")+path("M0 1700V1020C260 960 520 1010 760 930C940 870 1080 880 1200 840V1700Z","#b07a24")+path("M0 1700V1330C320 1250 700 1330 1200 1180V1700Z","#8a5a1a")+circle(860,430,190,"#f7e2a4")+terrace(560,1210,900,330,4,"#7a4d18","#5f3a10","#f7e2a4",0.35,0.9,False)
    r=random.Random(2)
    for i in range(11):
        t=i/10; q=t**1.5; x=lerp(790,250,q)+math.sin(q*4.4)*130*(0.4+q*0.6); y=lerp(930,1500,q); s=lerp(0.035,0.25,q); sd=1 if i%2 else -1; b+=f'<g transform="translate({f(x+sd*260*s)} {f(y)}) scale(1 0.72)">'+g(boot(0,0,s*1.2,i%2==1,"#3a1f0c",0.95),f"rotate({f(28+math.cos(q*4)*16)})")+"</g>"
    b+=fig(DA.fig_holmes("#2a1408","#f7e2a4"),950,1420,560,True)+fig(DA.shade_man("#2a1408","bowler","#f7e2a4"),1096,1450,520,True)
    return b+text("THE GAME","deco",190,70,250,"#2a1408",anchor="start",maxw=1060)+text("IS AFOOT","deco",190,70,450,BLOOD,anchor="start",maxw=1060)+line("M70 510H560",12,"#2a1408")+text("The Abbey Grange, 1904","fellr",40,70,580,"#2a1408",0.03,anchor="start")
def p_film():
    b=rect(0,0,PW,PH,"#0d1119")+glow(760,560,760,"#8a2a22",0.9)+"".join(poly([(0,90+i*92),(PW,250+i*92),(PW,292+i*92),(0,132+i*92)],"#f0a860",0.20) for i in range(12))+em(DA.noir(),640,640,1.24)+g("".join(poly([(0,90+i*92),(PW,250+i*92),(PW,262+i*92),(0,102+i*92)],"#0d1119",0.55) for i in range(12)),"")
    u,d=lin([(0,"#0d1119",0),(1,"#0d1119",1)]); b+=d+rect(0,900,PW,300,u)+rect(0,1198,PW,520,"#0d1119")+fig(DA.fig_lady("#05070b","#f0a860"),200,1230,420)
    return b+g(text("THE LAST","fat",150,600,1300,"#f4e6c4",0.02,maxw=760)+text("ALIBI","fat",330,600,1530,"#d9432f",0.02,maxw=1010),"rotate(-4 600 1400)")+text("EVERY CLOCK IN TOWN HAD A DIFFERENT STORY","sans",40,600,1610,GAS,0.05,maxw=1040)+text("a picture that was never made","felli",32,600,1662,"#8fa0ab")
def p_dartmoor():
    b=rect(0,0,PW,PH,"#f0e2bd")+rect(50,50,1100,1330,"#e9a24a")+clip("M50 50H1150V1380H50Z",sky(PW,900,[(0,"#c85a3a",1),(0.6,"#eba455",1),(1,"#f6d58e",1)])+circle(420,520,170,"#fff0c4")+"".join(rect(50,y,1100,z,"#f6d58e",0,0.5) for y,z in((420,12),(500,18),(596,26)))+path(hills(PW,760,60,5,6),"#a5566a")+path(hills(PW,880,50,8,6),"#6f3f62")+tor(760,850,1.5,"#5a3156","#6f3f62")+path(hills(PW,1010,40,12,6),"#3f5a52")+path("M50 1400V1130C300 1040 520 1080 700 1120C900 1160 1040 1120 1150 1080V1400Z","#26403c")+path("M560 1400C600 1300 740 1260 700 1190C670 1140 560 1130 610 1080C640 1050 700 1040 690 1010L712 1010C730 1050 680 1070 660 1096C640 1130 800 1150 820 1210C840 1290 760 1330 760 1400Z","#f0d79a")+g(DA.fig_hound("#1c1024","#fff0c4"),"translate(900 706) scale(2.5)")+"".join(path(f"M{x} {y}q-10 -40 -26 -54M{x} {y}q0 -44 4 -64M{x} {y}q12 -36 30 -48",stroke="#c6864e",w=6) for x,y in((130,1290),(230,1330),(330,1270),(950,1290),(1060,1240),(880,1340))))+line("M50 50H1150V1380H50Z",8)
    return b+text("DARTMOOR","deco",196,600,1548,"#26403c",0.02,maxw=1080)+text("BRING A LANTERN. STAY ON THE PATH.","sans",50,600,1640,BLOOD,0.06,maxw=1060)
def p_prints():
    b=rect(0,0,PW,PH,"#f3ead2")+line("M40 40H1160V1660H40Z",6)+text("KNOW YOUR PRINTS","slab",112,600,180,INK,0.02,maxw=1040)+line("M80 224H1120",5)+text("Five ridge patterns every reader of fingers looks for first","felli",42,600,284,BLOOD)
    for (k_,n,t_),(x,y) in zip((("loop","LOOP","Ridges enter and leave on the same side"),("whorl","WHORL","Ridges turn right round the middle"),("arch","ARCH","Ridges cross over a gentle hill"),("tented-arch","TENTED ARCH","The hill has a sharp ridgepole"),("double-loop","DOUBLE LOOP","Two loops curl into each other")),((230,480),(600,480),(970,480),(415,1010),(785,1010))):
        b+=print_(k_,x,y,350,"#20242e")+text(n,"sans",46,x,y+234,INK,0.04)+wraptext(t_,"fellr",32,x,y+280,"#4a3626",300,1.15)[0]
    b+=line("M80 1410H1120",4); s,_=wraptext("Then the detail: where a ridge ends, where it forks, where an island sits. Compare those too, never the pattern alone.","fellr",42,600,1474,INK,980,1.2); return b+s+text("These prints were grown by a computer and belong to nobody.","felli",32,600,1626,BLOOD)
def p_cipher():
    b=rect(0,0,PW,PH,"#22382f")+speckle(PW,PH,4,900,["#f4f0e0"],(0.6,1.8),(0.04,0.16))+line("M50 50H1150V1650H50Z",26,"#7a4a22")+line("M50 50H1150V1650H50Z",3,INK)+text("Can you read this?","hand",150,600,240,"#f4f0e0")
    for i,m in enumerate(("THE BUTLER","IS INNOCENT","ASK THE","GARDENER")): b+=dance(m,600,480+i*200,1.75,56,"#f4f0e0")
    b+=line("M130 1190H1070",4,"#f4f0e0",0.6)+text("the key","hand",70,600,1254,GAS)
    for i,c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ"): x,y=110+(i%13)*81.6,1390+(i//13)*150; b+=g(dancer(c,False,"#f4f0e0"),f"translate({f(x)} {y}) scale(0.95)")+text(c,"hand",44,x,y+40,GAS)
    return b+text("a flag marks the end of a word","hand",50,600,1300,"#cfe0d4")
def p_reward():
    b=rect(0,0,PW,PH,"#e6cf9c")+speckle(PW,PH,9,900,["#8a6b3c","#5d4527"],(0.8,4),(0.05,0.22))+vig(PW,PH,"#7a5523",0.5)+line("M50 50H1150V1650H50Z",12)+line("M74 74H1126V1626H74Z",4)
    b+=text("REWARD","slab",250,600,310,INK,0.02,maxw=980)+text("FOR INFORMATION LEADING TO","sans",50,600,396,INK,0.08,maxw=960)+rect(290,450,620,640,"#f1e2ba",0,1,f'stroke="{INK}" stroke-width="8"')+rect(306,466,588,608,"none",0,1,f'stroke="{INK}" stroke-width="3"')+em(DA.magnifier(),600,770,0.42)
    b+="".join(line(f"M150 {y}H1050",4,INK,0.75) for y in(1190,1280,1370))+text("last seen","felli",38,150,1180,BLOOD,anchor="start")+text("wearing","felli",38,150,1270,BLOOD,anchor="start")+text("apply to","felli",38,150,1360,BLOOD,anchor="start")
    return b+line("M150 1430H1050",3)+text("Discretion assured. Biscuits provided.","fell",56,600,1510,INK,maxw=900)+text("REFERENCE No.","type",32,150,1584,INK,anchor="start")+line("M430 1588H1050",3,INK,0.7)
P_=(PW,PH)
POSTERS=[("you-do-not-observe","An eye with a fingerprint for an iris",p_observe,P_),("eliminate-the-impossible","Eleven doors crossed out, one open",p_impossible,P_),("bricks-without-clay","A half-built wall of data",p_data,P_),("the-dog-did-nothing","A sleeping dog under the moon",p_dog,P_),("the-game-is-afoot","Footprints, a low sun and two walkers",p_afoot,P_),("the-last-alibi","Noir film poster for a film that does not exist",p_film,P_),("visit-dartmoor","Railway-style travel poster with one large dog",p_dartmoor,P_),("know-your-prints","Chart of five fingerprint patterns",p_prints,P_),("can-you-read-this","A stick-figure message on a chalkboard, with its key",p_cipher,P_),("reward-notice","Blank reward notice to fill in",p_reward,P_)]
# =============== PATTERNS, 800 x 800, seamless ===============
def toss(items,n=800):
    """Place each (x, y, radius, drawing) once and repeat it wherever it crosses an edge."""
    out=""
    for x,y,rad_,b in items:
        P=[(x+dx,y+dy) for dx in(0,-n,n) for dy in(0,-n,n) if -rad_<x+dx<n+rad_ and -rad_<y+dy<n+rad_]
        if len(P)==1: out+=g(b,f"translate({P[0][0]} {P[0][1]})")
        else: i=uid(); out+=f'<defs><g id="{i}">{b}</g></defs>'+"".join(f'<use href="#{i}" x="{px}" y="{py}"/>' for px,py in P)
    return out
def t_tweed(): u,d=tweed(s=100); return d+rect(0,0,800,800,u)
def t_clues():
    E=lambda fn,x,y,s,a: (x,y,520*s,g(fn(),f"rotate({a}) scale({s}) translate(-500 -500)")); return rect(0,0,800,800,"#22383a")+toss([E(DA.magnifier,150,150,0.22,0),E(DA.deerstalker,430,120,0.23,-8),E(DA.key,680,190,0.20,10),E(DA.calabash,250,390,0.22,6),E(DA.watch,520,370,0.18,12),E(DA.violin,760,480,0.24,0),E(DA.envelope,110,610,0.19,-12),E(DA.matchbox,380,640,0.18,8),E(DA.poison,600,650,0.17,-6)])+toss([(x,y,20,circle(0,0,6,"#d9a441")) for x,y in((300,250),(580,240),(60,370),(400,500),(690,340),(240,740),(500,770),(20,40))])
def t_dance():
    r=random.Random(1); A="ABCDEFGHIJKLMNOPQRSTUVWXYZ"; return rect(0,0,800,800,"#efe3c6")+toss([(50+i*100+(j%2)*50,120+j*133.33,70,g(dancer(A[(i*7+j*11)%26],(i+j*3)%7==0,["#1c2834","#1c2834","#93271f"][(i+2*j)%3]),"scale(1.05)")) for j in range(6) for i in range(8)])
def t_ridges(): return rect(0,0,800,800,"#14302b")+path(PRINTS["ridges"],"#2f6354",extra='fill-rule="evenodd"')
def t_wall():
    b=""; m=path("M0 -120C40 -60 72 -50 60 -4C52 32 20 32 0 12C-20 32 -52 32 -60 -4C-72 -50 -40 -60 0 -120Z","#7a2f2a")+path("M0 12C14 50 6 74 0 96C-6 74 -14 50 0 12Z","#7a2f2a")+path("M0 -86C20 -50 36 -40 30 -14C24 4 10 4 0 -8C-10 4 -24 4 -30 -14C-36 -40 -20 -50 0 -86Z","#5a1f1c")+"".join(path(f"M{s*66} 40C{s*120} 20 {s*130} -40 {s*90} -70C{s*104} -30 {s*90} 0 {s*56} 14Z","#7a2f2a") for s in(-1,1))
    return rect(0,0,800,800,"#5a1f1c")+toss([(x+(200 if j%2 else 0),y,150,m) for j,y in enumerate((100,300,500,700)) for x in(0,400)])+toss([(400,250,120,vr(0,0,0.62))])
def t_steps(): return rect(0,0,800,800,"#dfe8ee")+toss([(x+(34 if i%2 else -34),y,90,g(boot(0,0,0.13,i%2==1,"#8fa6b8"),f"rotate({a})")) for a,P in((38,[(80+i*100,720-i*100) for i in range(8)]),) for i,(x,y) in enumerate(P)]+[((x+400)%800+(34 if i%2 else -34)-0,y,60,g(DA.paw(),"rotate(38) scale(0.09) translate(-500 -560)")) for i,(x,y) in enumerate([(80+i*100,720-i*100) for i in range(8)])])
PATTERNS=[("cap-tweed","Deerstalker tweed check",t_tweed),("clue-toss","Lens, cap, pipe, key, watch and violin on dark green",t_clues),("dancing-figures","Stick-figure cipher letters on cream",t_dance),("ridge-lines","Fingerprint ridges running edge to edge",t_ridges),("bullet-wallpaper","Dark damask with a small V.R. in bullet holes",t_wall),("follow-the-hound","Boot prints and paw prints crossing pale snow",t_steps)]
# =============== LOOPS (SMIL, no script) ===============
def anim(attr,vals,T,extra=""): return f'<animate attributeName="{attr}" values="{";".join(vals)}" dur="{T}s" repeatCount="indefinite" {extra}/>'
def motion(P,T): return f'<animateTransform attributeName="transform" type="translate" values="{";".join(f"{x:.1f} {y:.1f}" for x,y in P)}" dur="{T}s" repeatCount="indefinite"/>'
def L_lens():
    T=6; n=72; P=[(400+150*math.sin(TAU*i/n),400+118*math.sin(2*TAU*i/n)) for i in range(n+1)]; i=uid(); s=0.42; R=286*s
    return print_("whorl",400,400,780,"#5d7476",0.45)+f'<defs><clipPath id="{i}"><circle cx="0" cy="0" r="{f(R)}">{motion(P,T)}</circle></clipPath></defs><g clip-path="url(#{i})">'+circle(400,400,560,"#f0e6cf")+print_("whorl",400,400,780,"#93271f",1)+f'</g><g>{motion(P,T)}{g(DA.magnifier(),f"scale({s}) translate(-385 -385)")}</g>'
def L_steps():
    T=4; n=12; out=""
    for i in range(n):
        a=i*TAU/n; rr_=290+(26 if i%2 else -26); x,y=400+rr_*math.cos(a),400+rr_*math.sin(a); v=[max(0.08,1-((j/24*n-i)%n)/n*1.15) if ((j/24*n-i)%n)>=0 else 0.08 for j in range(25)]
        out+=f'<g transform="translate({f(x)} {f(y)}) rotate({f(math.degrees(a)+180)})">'+boot(0,0,0.15,i%2==1,"#c2913f").replace("/>",">"+anim("opacity",[f"{q:.2f}" for q in v],T)+"</path>")+"</g>"
    return out+em(DA.magnifier(),420,420,0.26)
def drift(w,y,h,col,op,seed,T,n=9,left=True):
    """Fog that wraps: the same bank twice, one screen apart, moving by exactly one screen."""
    r=random.Random(seed); u,d=rad([(0,col,op),(0.55,col,op*0.45),(1,col,0)]); E="".join(f'<ellipse cx="{f(x+o)}" cy="{f(yy)}" rx="{f(rx)}" ry="{f(ry)}" fill="{u}"/>' for x,yy,rx,ry in[(r.uniform(0,w),y+r.uniform(-0.4,0.4)*h,r.uniform(0.16,0.32)*w,h*r.uniform(0.2,0.42)) for _ in range(n)] for o in(-w,0,w,2*w)); a,c=((0,0),(-w,0)) if left else ((-w,0),(0,0)); return d+f'<g>{motion([a,c],T)}{E}</g>'
def L_lamp():
    w,h,T=1920,1080,12; b=s_baker(w,h,True); fl=[0.9,1,0.94,1,0.86,0.98,1,0.92,1,0.95,0.88,1,0.9]
    return b+f'<g opacity="0.9">{anim("opacity",[str(q) for q in fl],T)}{glow(1240,304,420,"#ffd978",0.55)}</g>'+drift(w,820,260,"#b9ab74",0.40,3,T)+drift(w,960,220,"#8f9a80",0.42,8,T,8,False)
def L_rain():
    w,h,T=1920,1080,8; b=s_office(w,h,True); k=1.0; X=w*0.70; dy=h*0.78; W,H=640,520; wx,wy=X-W/2,dy-700; r=random.Random(3); H2=1040
    D=[(r.uniform(0,W+140),r.uniform(0,H2),r.uniform(30,70),round(r.uniform(0.2,0.55),2)) for _ in range(120)]; R="".join(f'<line x1="{f(x)}" y1="{f(y+o)}" x2="{f(x-l*0.12)}" y2="{f(y+l+o)}" stroke="#dbe6f4" stroke-width="2" stroke-opacity="{q}"/>' for x,y,l,q in D for o in(-H2,0)); out=b
    n=8; out+=g(clip(rr(0,0,W,H),f'<g><animateTransform attributeName="transform" type="translate" values="{f(H2*0.12)} 0;0 {H2}" dur="{T/n}s" repeatCount="indefinite"/>{R}</g>'),f"translate({f(wx)} {f(wy)})")+fig(DA.shade_man("#07090e","fedora","#ff9a7a"),X+110,dy+30,620,True)
    out+=clip(f"M{f(wx)} {f(dy-230)}H{f(wx+W)}V{f(dy+14)}H{f(wx)}Z",em(DA.typewriter(),X+10,dy-70,0.27))+rect(X-560+10,dy+11,1000,2,"#4a2a18",0,0)
    neon=[1,1,0.2,1,1,1,0.35,1,1,1,1,1,1,0.15,0.9,1,1]; return out+f'<g>{anim("opacity",[str(q) for q in neon],T)}{glow(wx+W*0.24,wy+H*0.42,260,"#ff5a5a",0.42)}{g(line(rr(-60,-136,120,272,10),5,"#ff9a8a",0.8),f"translate({f(wx+W*0.24)} {f(wy+H*0.42)})")}</g>'
def L_pipe():
    T=8; w=800; i=uid(); u,d=lin([(0,"#f7d98a",1),(1,"#d98a2e",1)]); out=d+f'<defs><clipPath id="{i}"><circle cx="400" cy="400" r="340"/></clipPath></defs>'+circle(400,400,352,INK)+circle(400,400,340,u)+f'<g clip-path="url(#{i})">'+line("M400 40V760M40 330H760",16,"#7a4a1a",0.55); bx,by=652,540
    for j in range(8):
        n=32; P=[]; O=[]; S=[]
        for q in range(n+1):
            t=((q/n)+j/8)%1; P.append((bx+math.sin(t*7+j)*26*t-120*t*t,by-430*t)); O.append(f"{max(0,min(1,t*8)*(1-t)**1.1*0.75):.2f}"); S.append(f"{0.25+1.5*t:.2f}")
        wrap=[q for q in range(1,n+1) if ((q/n)+j/8)%1<(((q-1)/n)+j/8)%1]
        for q in wrap: O[q]="0"; O[q-1]="0" if q-1>=0 else O[q-1]
        out+=f'<g opacity="0">{anim("opacity",O,T)}<g>{motion(P,T)}<g><animateTransform attributeName="transform" type="scale" values="{";".join(S)}" dur="{T}s" repeatCount="indefinite"/>{glow(0,0,74,"#fff8e8",0.95)}</g></g></g>'
    return out+g(DA.silhouette_holmes("#2a1408"),"translate(372 492) scale(0.64) translate(-500 -500)")+"</g>"
LOOPS=[("searching-lens","Loading animation: a lens sweeps a fingerprint and brings it into colour (transparent)",L_lens,(800,800)),("follow-the-footprints","Loading animation: boot prints walk in a circle round a lens (transparent)",L_steps,(800,800)),("three-pipe-problem","A silhouette thinks at the window while the smoke goes up",L_pipe,(800,800)),("lamp-in-the-fog","Baker Street with fog drifting past the gas lamp",L_lamp,(1920,1080)),("rain-on-the-blinds","The office window with falling rain and a failing neon sign",L_rain,(1920,1080))]
# =============== ELEMENTS: transparent, 1000 x 1000 ===============
def stand(fn,s=8.6,y=960,x=500): return lambda: g(fn(),f"translate({x} {y}) scale({s})")
RIM="#f4bb4e"
ELEMENTS=[("people","holmes","Sherlock Holmes in profile, deerstalker and curved pipe",DA.holmes),("people","holmes-no-pipe","Sherlock Holmes in profile, without the pipe",lambda: DA.holmes(False)),("people","watson","Dr Watson in profile, bowler and moustache",DA.watson),("people","the-adventuress","Woman in a feathered hat and veil",DA.adventuress),("people","constable","Constable in a custodian helmet",DA.constable),("people","young-detective","1920s detective with an eye enlarged in the lens",DA.sleuth),("people","private-eye","Private eye, hat low, collar up",DA.noir),("people","irregular","Street boy with a flat cap and a grin",DA.irregular),
("silhouettes","holmes-silhouette","Head in silhouette, one colour",DA.silhouette_holmes),("silhouettes","holmes-standing","Caped figure with cane, lit from the right",stand(lambda: DA.fig_holmes(INK,RIM))),("silhouettes","watson-standing","Figure in a bowler hat, lit from the right",stand(lambda: DA.shade_man(INK,"bowler",RIM))),("silhouettes","private-eye-standing","Figure in a fedora, lit from the right",stand(lambda: DA.shade_man(INK,"fedora",RIM))),("silhouettes","the-professor","Figure in a top hat, no light at all",stand(lambda: DA.shade_man(INK,"top"),8.4)),("silhouettes","the-adventuress-standing","Woman in a feathered hat, lit from the right",stand(lambda: DA.fig_lady(INK,RIM),8.4)),("silhouettes","hansom-cab","Hansom cab, driver and horse",stand(lambda: hansom(INK),4.4,780,480)),("silhouettes","steam-launch","Steam launch with lit cabin",stand(lambda: launch(INK),2.2,640)),
("animals","hound","The hound, eyes and jaws glowing",DA.hound),("animals","sleeping-dog","A dog doing nothing",stand(sleepdog,1.1,640,530)),("animals","goose","A goose with a secret",DA.goose),("animals","snake-on-bell-rope","Speckled snake wound round a bell-rope",DA.snake),
("hats and pipes","deerstalker","Deerstalker cap, tweed, flaps tied up",DA.deerstalker),("hats and pipes","bowler","Bowler hat",DA.bowler),("hats and pipes","top-hat","Top hat",DA.tophat),("hats and pipes","fedora","Fedora",DA.fedora),("hats and pipes","calabash-pipe","Curved calabash pipe",DA.calabash),("hats and pipes","clay-pipe","Long clay pipe",DA.claypipe),("hats and pipes","briar-pipe","Briar pipe",DA.briar),("hats and pipes","tobacco-slipper","Persian slipper used as a tobacco jar",DA.slipper),
("tools","magnifying-glass","Brass magnifying glass, see-through lens",DA.magnifier),("tools","magnifier-ring","Magnifying glass with an empty ring, to place over your own picture",lambda: DA.magnifier(False)),("tools","bullseye-lantern","Police bull's-eye lantern, lit",DA.bullseye),("tools","lantern-beam","Beam of light to put in front of the lantern",DA.beam),("tools","notebook","Notebook with three questions",DA.notebook),("tools","microscope","Brass microscope",DA.microscope),("tools","chemistry-set","Flask, burner and test tubes",DA.chemistry),("tools","camera","Press camera with flash",DA.camera),("tools","handcuffs","Handcuffs",DA.handcuffs),("tools","violin","Violin and bow",DA.violin),("tools","doctors-bag","Doctor's bag marked J. H. W.",DA.doctorbag),
("clues","fingerprint-loop","Fingerprint, loop",fingerprint("loop")),("clues","fingerprint-whorl","Fingerprint, whorl",fingerprint("whorl")),("clues","fingerprint-arch","Fingerprint, arch",fingerprint("arch")),("clues","fingerprint-tented-arch","Fingerprint, tented arch",fingerprint("tented-arch")),("clues","fingerprint-double-loop","Fingerprint, double loop",fingerprint("double-loop")),("clues","boot-print","Hobnailed boot print",DA.bootprint),("clues","boot-trail","Trail of boot prints, fading",DA.trail),("clues","paw-print","Print of a very large dog",DA.paw),("clues","key","Old brass key",DA.key),("clues","padlock","Padlock",DA.padlock),("clues","pocket-watch","Pocket watch, stopped at 8:31",DA.watch),("clues","poison-bottle","Blue poison bottle",DA.poison),("clues","paper-knife","Jewelled paper-knife",DA.paperknife),("clues","blue-gem","Large blue gem",DA.gem),("clues","orange-pips","Five orange pips and an envelope",DA.pips),("clues","matchbox","Box of matches and one struck",DA.matchbox),("clues","chess-knight","Black knight",DA.knight),
("papers","sealed-letter","Envelope with a red wax seal",DA.envelope),("papers","telegram","Telegram: come at once",DA.telegram),("papers","newspaper","Evening paper with a locked-room headline",DA.newspaper),("papers","ransom-note","Cut-out letters: bring the last biscuit",DA.ransom),("papers","case-file","Case file, confidential",DA.casefile),("papers","fingerprint-card","Card with five prints and blank lines",DA.print_card),
("board pieces","photo-blank","Instant photo frame, blank",DA.photo()),("board pieces","photo-alley","Photo of a figure in an alley",DA.photo(DA._alley)),("board pieces","index-card","Index card, blank",DA.index_card),("board pieces","sticky-note","Yellow note, blank",DA.sticky),("board pieces","paper-scrap","Torn paper, blank",DA.scrap),("board pieces","evidence-tag","Evidence tag with blank lines",DA.evtag),("board pieces","evidence-bag","Evidence bag with a key inside",DA.evbag),("board pieces","pin-red","Red push pin",DA.pin("#c23a2e","#5a120e","#ea8a7d")),("board pieces","pin-blue","Blue push pin",DA.pin("#2f6fbd","#12305a","#8fb4e4")),("board pieces","pin-yellow","Yellow push pin",DA.pin("#e3b23f","#7a5520","#f8e2a0")),("board pieces","red-string","Red string between two pins",DA.string),("board pieces","barrier-tape","Do-not-cross tape",DA.tapestrip),
("stamps","stamp-case-closed","Rubber stamp: case closed",stamp("CASE CLOSED")),("stamps","stamp-unsolved","Rubber stamp: unsolved",stamp("UNSOLVED","FOR NOW","#25406b")),("stamps","stamp-solved","Rubber stamp: solved",stamp("SOLVED","TOLD YOU SO","#2f6354")),("stamps","stamp-clue","Rubber stamp: clue",stamp("CLUE")),("stamps","stamp-red-herring","Rubber stamp: red herring",stamp("RED HERRING")),
("room and street","door-221b","Front door of 221B",DA.door),("room and street","street-sign","Baker Street sign",DA.streetsign),("room and street","gas-lamp","Gas street lamp, lit",DA.gaslamp),("room and street","candle","Candle in a brass holder",DA.candle),("room and street","desk-lamp","Green desk lamp, lit",DA.desklamp),("room and street","typewriter","Typewriter: the facts are these",DA.typewriter),("room and street","telephone","Candlestick telephone",DA.telephone),("room and street","coffee","Cup of black coffee",DA.coffee)]
def cipher_sheet():
    b=rect(0,0,1600,1000,"#efe3c6")+line("M30 30H1570V970H30Z",5)+text("THE LODGERS' ALPHABET","slab",70,800,130,INK,0.03)
    for i,c in enumerate(DA.CIPHER): x,y=(130+(i%9)*167.5),345+(i//9)*245; b+=g(dancer(c),f"translate({f(x)} {y}) scale(1.5)")+text(c,"sans",40,x,y+52,BLOOD)
    return b+g(dancer("E",True),"translate(1462 835) scale(1.5)")+text("E, end of word","fellr",30,1468,884,INK)
def base_picture():
    w=1200; b=sky(w,w,[(0,"#1f5a78",1),(0.45,"#6fa8a8",1),(0.72,"#f3cf8a",1),(1,"#e79a55",1)])+glow(930,330,420,"#fff3c8",0.85)+circle(930,330,96,"#fff6d8")+skyline(w,1004,17,"#4f7f86",2.2,470)+terrace(640,w+40,1010,430,4,"#8a4a34","#5a2a20","#ffe08a",0.45,1.25)+rect(0,1000,w,220,"#5a4634")
    return b+em(DA.gaslamp(),1010,700,0.74)+em(DA.holmes(),500,690,1.06)
# =============== output ===============
RE,HE,AR,WI,CU="resilience-and-endurance","heritage-and-tradition","creativity-and-arts","wisdom-and-learning","innovation-and-curiosity"
TYPES=["casebook","elements","cipher","scenes","posters","patterns","loops"]
def build(only=()):
    index=json.load(open(OUT+"/kit.json")) if only and os.path.exists(OUT+"/kit.json") else []; index=[r for r in index if r["type"] not in only]
    for t_ in (only or TYPES): shutil.rmtree(f"{OUT}/{t_}",ignore_errors=True)
    def write(sub_,name,w,h,fn,desc,use,values,form="",**kw):
        if only and sub_ not in only: return
        os.makedirs(f"{OUT}/{sub_}",exist_ok=True); reset(); fname=f"{name}{'--'+form if form else ''}.svg"; open(f"{OUT}/{sub_}/{fname}","w",encoding="utf-8").write(svg(w,h,fn()))
        index.append(dict(file=f"{sub_}/{fname}",name=name,type=sub_,form=form or sub_,width=w,height=h,description=desc,culture_values=values,suggested_use=use,origin="original artwork generated by tools/detective_kit.py",**kw))
    for i,(n,ti,y,fn,cap,note) in enumerate(CASES): write("casebook",f"{i+1:02d}-{n}",1200,1200,casebook(i),ti,"story cards, chapter openers, quiz covers",[WI,HE],text=cap,note=note,first_published=y)
    for gr,n,d,fn in ELEMENTS: write("elements",n,1000,1000,fn,d,"transparent layer for scenes, stickers and case boards",[CU,AR],group=gr)
    write("cipher","cipher-sheet",1600,1000,cipher_sheet,"All 26 letters of the stick-figure cipher","puzzle key",[CU,WI])
    if not only or "cipher" in only:
        C={}
        for c in DA.CIPHER:
            for fl in(False,True): n=f"{c.lower()}{'-end' if fl else ''}.svg"; reset(); open(f"{OUT}/cipher/{n}","w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-50 -94 100 100" width="400" height="400">{dancer(c,fl)}</svg>'); C.setdefault(c,{})["end_of_word" if fl else "letter"]=f"cipher/{n}"
        json.dump(dict(note="Our own alphabet. The idea of a dancing-men cipher is Conan Doyle's (1903); these figures and this key are not the ones in the story.",rule="Write without spaces. The last letter of each word carries a flag; the last word of a message has none.",letters=C),open(f"{OUT}/cipher/cipher.json","w"),indent=1)
    for n,d,fn in SCENES:
        write("scenes",n,1920,1080,lambda: fn(1920,1080,True),d,"login or title background: art right, form left",[CU,HE],"desktop"); write("scenes",n,1080,1920,lambda: fn(1080,1920,False),d,"mobile splash: art top, form bottom",[CU,HE],"mobile")
    for n,d,fn,(w,h) in POSTERS: write("posters",n,w,h,fn,d,"poster, cover or slide",[WI,AR])
    for n,d,fn in PATTERNS: write("patterns",n,800,800,fn,d,"seamless tile for backgrounds and print",[AR,HE])
    for n,d,fn,(w,h) in LOOPS: write("loops",n,w,h,fn,d,"loading animation" if w==800 else "animated background",[CU])
    index.sort(key=lambda r: TYPES.index(r["type"])); json.dump(index,open(OUT+"/kit.json","w"),indent=1,ensure_ascii=False); print(len(index),dict(collections.Counter(r["type"] for r in index)))
if __name__=="__main__":
    if sys.argv[2:3]==["base"]: reset(); print(svg(1200,1200,base_picture()))                          # for tools/sisyphus_series.mjs
    else: build(tuple(sys.argv[2:]))
