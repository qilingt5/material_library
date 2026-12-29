"""Original artwork for the Greek myths collection: twelve motifs, each as a colour plate, three story moments in a Greek vase
technique, backgrounds and transparent elements, plus posters, patterns and loops.
usage: myths_kit.py fontcache [type ...]   -> assets/myths_kit/{plates,moments,scenes,elements,posters,patterns,loops}/*.svg + kit.json
Then: KIT=myths_kit node tools/sisyphus_render.js   (WebP exports)"""
import collections, json, os, shutil, sys
from myths_art import *
from sisyphus_kit import svg, climber, on_slope, slope
from perspectives_kit import share, paperbg, frame2, ptitle, wraptext, twidth, MU, WI, HE, CU, TW, CO, IE, LE, GR, TR, TC, RA
from detective_kit import toss, anim, motion
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),".."); OUT=ROOT+"/assets/myths_kit"
W0,H0=1080,872; N=NAT; ROMAN=["I","II","III","IV","V","VI","VII","VIII","IX","X","XI","XII"]
def medal(x,y,r,c,body): return circle(x,y,r,c,1,f'stroke="{INK}" stroke-width="4"')+circle(x,y,r-6,"none",1,f'stroke="{PAPER}" stroke-width="1.6" stroke-opacity="0.7"')+clip(ell(x,y,r-3,r-3),body)
def plate(n,title,sub,greek,body,ac,icon):
    b=rect(0,0,1200,1200,PAPER)+speckle(1200,1200,n*7,170,["#8a6b3c","#5d4527"],(0.8,2.6),(0.06,0.24))+line("M24 24H1176V1176H24Z",5)+line("M36 36H1164V1164H36Z",2)
    b+=g(clip(f"M0 0H{W0}V{H0}H0Z",body),"translate(60 60)")+line(f"M60 60H{60+W0}V{60+H0}H60Z",6)+rect(60,948,1080,30,ac)+meander(66,953,1068,20,PAPER,th=3)+line("M60 948H1140V978H60Z",3.5)
    b+=text(title,"fell",74,600,1052,INK,maxw=780)+text(sub,"felli",37,600,1100,ac,0.01,maxw=800)+inscribe(greek,600,1122,24,INK,w=1.0)
    return b+medal(118,1070,46,ac,text(ROMAN[n-1],"fell",44,118,1085,PAPER,maxw=66))+medal(1082,1070,46,ac,g(icon,"translate(1082 1070)"))
# =============== TWELVE PLATES ===============
def p_tantalus():
    b=sky(W0,480,[(0,"#0f343c",1),(0.55,"#3d7f7a",1),(1,"#f0d398",1)])+glow(210,440,380,"#ffe3a4",0.85)+circle(210,452,60,"#fff0c8")+path(hills(W0,410,34,5),"#2f6664",INK,3)+path(hills(W0,446,16,9),"#214d4f",INK,3)
    u,d=lin([(0,"#3f9490",1),(0.35,"#1c5a62",1),(1,"#061a22",1)]); b+=d+rect(0,474,W0,400,u)+"".join(rect(150+random.Random(i).uniform(-60,60),480+i*9,120-i*4,3,"#ffe9b8",1,0.7-i*0.05) for i in range(10))
    tan=N.man(dict(hip=(0,-52),lean=-4,head=-24,hand1=(25,-109),hd1=-62,hand2=(-24,-66),hd2=70,foot1=(9,0),foot2=(-9,0)),col="#8c6a4a"); b+=put(450,1058,tan,6.7)
    v,e=lin([(0,"#2f8583",0.42),(0.25,"#14525c",0.66),(1,"#061a22",0.94)]); b+=e+rect(0,474,W0,400,v)
    b+="".join(f'<ellipse cx="478" cy="474" rx="{70+i*52}" ry="{9+i*8}" fill="none" stroke="#dff3ea" stroke-width="{f(4.4-i*0.7)}" opacity="{0.9-i*0.16:.2f}"/>' for i in range(5))+water(W0,478,380,4,["#9fd6cc","#5fb0ab","#e9f6ea"],46)
    return b+gust(610,300,0.78,"#fff6df",0.75,5)+gust(700,190,0.6,"#fff6df",0.55,5)+g(bough(N,3,6,470,bend=26),"translate(1110 74) rotate(7)")+g(bough(N,8,4,300,bend=-20),"translate(1110 10) rotate(-4)")
def eaglef(T,x,y,s,flip=True): return put(x,y,eagle(0,0,1,"#4b3524","#160f0a","#f2e2bd",BRASS) if T.name=="colour" else eagle(0,0,1,T.d,T.l,T.white,T.acc),s,flip)
def titan(T,**k): return T.man(dict(hip=(0,-51),lean=-3,head=12,hand1=(24,-107),hd1=-70,hand2=(-23,-106),hd2=-110,foot1=(13,0),foot2=(-8,0),fa1=0,grip="fist",**k))
def p_prometheus():
    b=sky(W0,760,[(0,"#1d1a38",1),(0.45,"#6b3556",1),(0.8,"#e07c4c",1),(1,"#f6c987",1)])+glow(860,640,420,"#ffc987",0.6)+peaks(W0,650,4,"#5a4766","#f3e4dc",INK,6,(190,360))+path(hills(W0,700,24,3),"#3a2c4a",INK,3)+path(hills(W0,770,20,8),"#241c33",INK,3)
    for i,(x,y,s) in enumerate(((760,752,0.55),(850,764,0.6),(930,748,0.5),(1010,770,0.62),(700,800,0.8),(820,822,1.0),(990,836,1.25))): b+=campfire(x,y,s)
    b+="".join(put(x,y,flat(N.man(dict(**SEAT)|dict(hip=(0,-26),lean=16,hand1=(24,-40)),cracks=False),"#120d18"),s,fl) for x,y,s,fl in((944,846,0.72,False),(1042,848,0.72,True),(786,828,0.56,False),(858,828,0.56,True)))
    C=[(-40,-40),(800,-40),(742,26),(610,34),(566,96),(440,140),(392,250),(420,360),(380,480),(414,600),(560,676),(690,726),(706,800),(760,920),(-40,920)]; b+=crag(C,"#7b6a78",5,INK,5,"#372b42","#cba796",44)
    x,y,s=486,690,5.5; w1,w2=(x+24*s,y-106*s),(x-23*s,y-105*s); b+=chain([(660,26),w1],13,"#3b3a44","#0f0e16")+chain([(330,60),w2],13,"#3b3a44","#0f0e16")+chain([(400,640),(x-6*s,y-6*s)],11,"#3b3a44","#0f0e16")+circle(660,26,13,"#3b3a44",1,f'stroke="{INK}" stroke-width="5"')+circle(330,60,13,"#3b3a44",1,f'stroke="{INK}" stroke-width="5"')
    b+=put(x,y,rim(titan(N),"#ffc27a",1.0,-0.4),s)+"".join(circle(w[0],w[1]+8,17,"none",1,'stroke="#0f0e16" stroke-width="9"')+circle(w[0],w[1]+8,17,"none",1,'stroke="#8f8c98" stroke-width="4.6"') for w in(w1,w2))
    return b+eaglef(N,842,360,6.2)
def p_odysseus():
    b=sky(W0,600,[(0,"#274b6d",1),(0.45,"#c9705a",1),(1,"#ffd489",1)])+glow(400,470,520,"#ffe6a6",0.9)+rays_(400,470,150,760,40,"#fff0c0",0.22,4)+circle(400,470,118,"#fff1c4")+"".join(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{k}" fill="#7a3f5c" opacity="0.5"/>' for x,y,a,k in((820,120,190,14),(900,150,240,12),(120,210,200,13),(60,238,150,9)))
    b+=swell(W0,560,300,("#3a7f8d","#1b4f63"),INK,3,4,13,120)
    R=[(770,900),(782,700),(740,620),(800,560),(790,470),(850,430),(930,408),(1010,430),(1130,380),(1130,900)]; b+=crag(R,"#6d5a68",7,INK,5,"#372b42","#c79a86",26)+crag([(-40,900),(-40,560),(30,540),(70,600),(60,680),(120,740),(130,900)],"#5a4a5c",9,INK,5,None,None,14)
    b+=put(912,424,siren(N,"lyre"),3.6,True)+put(1040,424,siren(N,"none","#3f6f7d"),2.9,True)+put(24,556,siren(N,"none","#8a6a3c"),2.4)
    b+="".join(line(f"M{x} {y}l{a} {c}",7,CREAM)+circle(x,y,6,CREAM)+circle(x+a,y+c,6,CREAM) for x,y,a,c in((800,640,44,12),(850,664,30,-20),(900,628,46,4)))+g(path("M-16 0C-22 -26 22 -26 16 0L8 4V14H-8V4Z",CREAM,INK,3)+circle(-7,-6,4.6,INK)+circle(7,-6,4.6,INK),"translate(872 612)")
    b+=g(galley(N,stripe=N.red,bound=N.man(dict(hip=(0,-52),lean=5,head=-20,a1=(-20,10),a2=(-26,6),foot1=(4,0),foot2=(-3,0)),col="#e9dcbd"),crew=7),"translate(400 676) rotate(-3) scale(1.06)")
    return b+line("M640 300q28 -18 56 0t56 0M664 344q24 -16 48 0t48 0M620 252q24 -16 48 0t48 0",4,CREAM,0.7)+swell(W0,716,170,("#2c6a7c","#123a4e"),INK,8,3,20,170)
def seat_(seed=3,n=40): P=[q for t,N_ in SA.hull(seed,n) for q in t]; return max(range(0,360,3),key=lambda a: max(q[0]*math.sin(math.radians(a))+q[1]*math.cos(math.radians(a)) for q in P))
ROLL=seat_()                                                                 # turn the stone so that a corner touches the ground
def stoneman(T,R=42,ph=0.12,strain=0.6,rock="granite",st=None): return climber(st or T.st(),ph,R,strain,3,rock,T.l,ROLL)
def p_sisyphus():
    b=sky(W0,872,[(0,"#140d1a",1),(0.45,"#4b1b2c",1),(0.8,"#b8452c",1),(1,"#e98a45",1)])+glow(890,330,460,"#ffb168",0.85)
    b+="".join(poly([(x-w,-20),(x+w,-20),(x+w*0.1,h)],c,1,f'stroke="{INK}" stroke-width="3"') for x,w,h,c in((60,70,230,"#2a1826"),(170,46,130,"#38202f"),(300,60,190,"#2a1826"),(430,40,100,"#38202f"),(560,56,150,"#2a1826"),(720,44,90,"#38202f"),(860,60,120,"#2a1826"),(1010,70,170,"#2a1826")))
    b+=path(hills(W0,700,40,6),"#6b2430",INK,3); S=slope(-40,900,31); P=[(-60,920),S(0),S(300,-6),S(620,5),S(900,-4),S(1130,0),S(1240,24),(1140,420),(1140,920)]
    b+=crag(P,"#3a2430",4,INK,6,"#1a1018","#7a4a48",44)+line("M"+"L".join(f"{f(a)} {f(c)}" for a,c in[S(20,16),S(300,12),S(640,20),S(980,14)]),5,"#c96a45",0.5)+line("M"+"L".join(f"{f(a)} {f(c)}" for a,c in[S(20,32),S(300,30),S(640,38),S(980,30)]),3,"#c96a45",0.35)
    b+="".join(line(f"M{f(q[0])} {f(q[1])}v-58M{f(q[0])} {f(q[1]-20)}l-14 -20M{f(q[0])} {f(q[1]-24)}l13 -22",3.4,"#8fa08a")+"".join(circle(q[0]+a,q[1]+c,6,"#f1e6dc",1,f'stroke="{INK}" stroke-width="1.6"') for a,c in((0,-62),(-14,-42),(13,-48),(-6,-54),(7,-56))) for q in [S(60,34),S(130,50),S(210,40),S(760,90),S(840,70)])
    return b+on_slope(S(330),31,4.9,rim(stoneman(N),"#ffb168",0.9,-0.5))
def icarus(T,fall=True): return g(T.man(dict(hip=(0,-52),lean=-16,bend=-3,head=-20,hand1=(26,-96),hd1=-30,hand2=(-27,-92),hd2=200,foot1=(20,-10),foot2=(-14,2),fa1=-20,fa2=30),beard=False,col=T.red,mid=daedal_wing(T,(-4,-74),0.95,ang=-34)+daedal_wing(T,(-3,-74),0.98,ang=14)),"rotate(152 0 -55)" if fall else "rotate(64 0 -55)")
def flyer(T,old=True,**k): return g(T.man(dict(hip=(0,-52),lean=6,head=-26,hand1=(20,-100),hd1=-60,hand2=(12,-104),foot1=(3,0),foot2=(-6,1),fa1=40,fa2=40),beard=old,mid=daedal_wing(T,(-3,-76),0.95,ang=-30)+daedal_wing(T,(-2,-75),0.95,ang=8),**k),"rotate(72 0 -55)")
def feathers(T,P,seed=2): r=random.Random(seed); return "".join(feather(x,y,r.uniform(-80,80),r.uniform(0.35,0.75),T) for x,y in P)
def p_icarus():
    u,d=rad([(0,"#fff8d8",1),(0.22,"#ffdf8a",1),(0.5,"#f2b15c",1),(0.8,"#6fa6a8",1),(1,"#23617c",1)],0.5,0.5,0.5); b=d+circle(800,150,1100,u)+rays_(800,150,130,980,64,"#fffbe6",0.32,5)+circle(800,150,112,"#fffbe6",1,f'stroke="#d98a3a" stroke-width="4"')
    b+=swell(W0,640,260,("#4c93a0","#174a63"),INK,6,5,14,130,"#e6f4ea")+crag([(-40,900),(-40,600),(60,584),(130,620),(220,640),(260,700),(330,740),(380,900)],"#8f8a5c",4,INK,5,"#4d5236","#d3c489",20)
    ox=path("M0 0C-6 -22 -2 -36 14 -38H66C74 -50 92 -52 100 -42L106 -30L96 -24L84 -26L78 0H70L68 -16H20L14 0Z","#5b3a2a",INK,2.6)+line("M94 -48q6 -10 14 -8",3); b+=g(ox,"translate(120 640) rotate(6) scale(0.8)")+line("M72 640L118 624M70 636l-22 14",4,INK)+put(52,632,N.rob(dict(hip=(0,-50),lean=14,foot1=(12,0),foot2=(-12,0),hand1=(26,-52),hand2=(24,-54)),robe="#d9c79c",mantle=False,cracks=False) if False else N.man(dict(hip=(0,-50),lean=16,foot1=(12,0),foot2=(-12,0),hand1=(26,-50),hand2=(24,-54)),col="#d9c79c"),0.78)
    b+=g(galley(N,stripe=None,sail="full",crew=5,sailc="#f0d9a8"),"translate(930 716) scale(0.32)")+put(132,300,flyer(N,col="#2f5d7a",hair="#d8d2c4"),2.05)
    P=[(610,250),(660,330),(560,200),(700,240),(380,300),(350,420),(640,470),(420,540),(520,590),(300,520),(600,150),(700,390)]; b+="".join(circle(x+20,y+24,5,"#ffd36a",1,'stroke="#a8691f" stroke-width="2"') for x,y in P)+feathers(N,P)
    return b+put(500,620,rim(icarus(N),"#fff1bd",0.9,0.9),5.0)
def charon(T,stand=True,**k):
    p=dict(hip=(0,-50),lean=16,bend=3,head=4,foot1=(15,0),foot2=(-13,0),fa2=12,hand1=(25,-80),hand2=(20,-52),grip="fist"); S=skeleton(p); a,b_=S["wr1"],S["wr2"]; q=sub(a,b_); L=math.hypot(*q); u=(q[0]/L,q[1]/L); pole=lambda c,w: path(f"M{f2(b_[0]-u[0]*78)} {f2(b_[1]-u[1]*78)}L{f2(a[0]+u[0]*34)} {f2(a[1]+u[1]*34)}",stroke=c,w=w)
    return pole(T.l,3)+pole(T.d2,1.8)+T.man(p,hair="#d6d2c2" if T.name in("colour","white") else None,col=T.red,front=petasos(head_paths(S),"#6b4a2c" if T.name=="colour" else T.d,T.l),**k)
def p_charon():
    b=sky(W0,872,[(0,"#060b10",1),(0.4,"#12282d",1),(0.62,"#3f6a63",1),(1,"#0a161b",1)])+fogbank(W0,420,220,"#9dc0ae",0.5,3)+path(hills(W0,300,60,4,h=0).split("L")[0]+f"L{W0+60} -60H-60Z","#0b1216",INK,4)
    b+=path(hills(W0,456,10,7),"#1a2a2c",INK,3)+"".join(put(20+i*47+random.Random(i).uniform(-10,10),470+random.Random(i+40).uniform(-8,14),soul(N,round(0.42+0.3*random.Random(i+9).random(),2),1,i%4==1,i),1.35+0.3*random.Random(i+3).random(),i%3==0) for i in range(24))+fogbank(W0,470,60,"#9dc0ae",0.4,8)
    u,d=lin([(0,"#27504f",1),(1,"#050c11",1)]); b+=d+rect(0,484,W0,400,u)+water(W0,490,300,5,["#6fa39a","#3e6f6c","#b9d6c9"],60)
    x,y,s=520,690,5.5; b+=glow(x+30*s,y-52*s,330,"#ffcf6e",0.75)+put(x-24*s,y-6*s,charon(N),s*0.98)+put(x+10*s,y-4*s,soul(N,0.95,0.86,True,2),s*0.9)+put(x+31*s,y-4*s,soul(N,0.8,0.8,False,6),s*0.86)+put(x,y,boat(0,0,1,"#4a2f1e",INK,N.red,CREAM),s)
    cx,cy=x+10*s+28*0.86*s*0.9,y-4*s-68*0.86*s*0.9; b+=glow(cx,cy,90,"#ffe7a0",1)+obol(cx,cy,17)+rays_(cx,cy,26,58,12,"#fff2c4",0.9,3)
    return b+water(W0,730,130,9,["#8fbcae","#2c5552","#d6e8d8"],34)
def basket(T,x,y,s): return g("".join(circle(a,-46+c,17,k,1,f'stroke="{T.l}" stroke-width="3"')+line(f"M{a-10} {-50+c}q10 -8 20 2M{a-12} {-42+c}q12 -8 24 2",1.8,T.l,0.7) for a,c,k in((-22,0,T.red),(4,-6,T.white),(26,2,T.gold)))+path("M-48 -40L-36 0H36L48 -40Z",T.d2,T.l,4)+line("M-44 -28H44M-40 -14H40M-24 -40L-18 0M0 -40V0M24 -40L18 0",2.4,T.l,0.7),f"translate({x} {y}) scale({s})")
def lampstand(T,x,y,h,lit=True): return path(f"M{x} {y}V{y-h}M{x-34} {y}L{x} {y-34}L{x+34} {y}",stroke=T.l,w=11)+path(f"M{x} {y}V{y-h}M{x-34} {y}L{x} {y-34}L{x+34} {y}",stroke=T.gold,w=6)+path(f"M{x-34} {y-h}H{x+34}L{x+22} {y-h+18}H{x-22}Z",T.gold,T.l,4)+(campfire(x,y-h,1.35) if lit else "")
PEN=lambda T,hand,h2,head=0,look=1,**k: T.rob({**CALM,"lean":4,"head":head,"look":look,"hand1":hand,"hd1":-20,"hand2":h2,"hd2":-30},female=True,**k)
def window_(x,y,w,h,body): d=f"M{x} {y}H{x+w}V{y+h}H{x}Z"; return clip(d,body)+line(d,16,INK)+line(d,9,"#cdb58a")+line(f"M{x+w/2} {y}V{y+h}",5)
def p_penelope():
    F=700; half=lambda s: f"M{0 if s<0 else 540} -10H{540 if s<0 else 1090}V882H{0 if s<0 else 540}Z"
    day=sky(540,F,[(0,"#f6d998",1),(1,"#f3e6c2",1)])+window_(60,70,150,190,rect(60,70,150,190,"#8fc3cf")+circle(170,130,28,"#fff3c4")+path(hills(300,240,8,3),"#7f9a63"))+shaft_(60,70,210,260,430,872)+rect(0,60,540,18,"#c96a45")+meander(0,24,540,30,"#a5302a",th=4)+rect(0,F,540,200,"#d9b57c")
    nt=g(sky(540,F,[(0,"#0b1430",1),(1,"#22345c",1)])+rect(0,60,540,18,"#4a3a5c")+meander(0,24,540,30,"#6f86b8",th=4)+rect(0,F,540,200,"#1c2340"),"translate(540 0)")+window_(870,70,150,190,rect(870,70,150,190,"#0a1026")+stars(1080,260,120,4)+moon(960,150,24))
    b=clip(half(-1),day+g(loom(N,0.86,w=330,h=470),"translate(540 806) scale(1.28)"))+clip(half(1),nt+glow(996,430,420,"#ffb04a",0.7)+g(loom(N,0.5,True,w=330,h=470),"translate(540 806) scale(1.28)")+f'<path d="{half(1)}" fill="#0d1a40" opacity="0.24"/>')
    b+=put(196,832,PEN(N,(31,-80),(30,-66),-4),6.0)+put(850,832,rim(PEN(N,(31,-70),(29,-54),10,over="#7a2a3a",robe="#c9c3b4"),"#ffc67a",-1.0,-0.4),6.0,True)+basket(N,382,846,1.15)+lampstand(N,1010,846,400)
    b+=path("M700 700C680 780 720 820 760 830S840 850 860 846S900 830 880 820S800 836 790 850",stroke="#8c2a3a",w=4)+path("M690 690C700 770 660 800 690 836S770 860 800 842",stroke=CREAM,w=4)
    return b+line("M540 -10V882",7)+line("M540 -10V882",2.4,BRASS_L)
def shaft_(x,y,x2,y2,a,c): u,d=lin([(0,"#fff6d0",0.7),(1,"#fff6d0",0)]); return d+poly([(x,y),(x2,y),(a+80,c),(a-160,c)],u,1)
SUP=lambda T: T.man(dict(hip=(0,-52),lean=4,head=-4,hand1=(27,-76),hd1=-60,hand2=(20,-60),foot1=(8,0),foot2=(-7,0),grip="fist"),beard=False,col=T.white if T.name=="colour" else None,front=g(path("M0 6C2 -8 4 -18 10 -30",stroke=T.l,w=2)+"".join(leaf(3+i*1.5,-6-i*5.4,-40 if i%2 else -130,9,3,T.leaf,T.l,0.6) for i in range(5))+path("M-1 -2q4 4 8 0M0 3q4 4 7 0",stroke=T.white,w=1.6),"translate(28 -80)"))
def furyc(T): return fury(T,False,"snake")
def p_orestes():
    b=sky(W0,560,[(0,"#6f93a8",1),(0.6,"#efcf9c",1),(1,"#f8e6bf",1)])+glow(760,470,420,"#fff0c4",0.8)+path(hills(W0,470,24,5),"#9fae92",INK,3)
    b+=crag([(-40,900),(-40,330),(30,300),(120,270),(330,262),(420,290),(452,370),(520,430),(560,520),(560,900)],"#c9a679",6,INK,4.5,"#8a6448","#f0d6a6",26)+g(temple(N,8,c="#f4e8cd"),"translate(226 256) scale(1.12)")+g(temple(N,4,c="#f4e8cd"),"translate(392 284) scale(0.5)")
    b+=path(f"M-20 660C200 620 420 640 540 636S900 620 1100 650V900H-20Z","#dcc096",INK,4)+"".join(line(f"M{x} {y}l{a} 6",2.4,INK,0.4) for x,y,a in((60,700,60),(260,680,40),(420,730,70),(760,700,50),(930,716,70),(620,690,40)))
    b+=shp("M400 640H680V664H400Z","#e9dcc0",5)+shp("M424 664H458V760H424ZM622 664H656V760H622Z","#cdb58a",5)+urn(N,474,640,0.86,"#b5713a")+urn(N,606,640,0.86,"#8d99a0")
    b+=put(1070,790,fury(N,False,"none","#4a2f45",8),5.0,True)+put(972,796,fury(N,False,"none","#3b3550"),5.1,True)+put(250,770,SUP(N),5.2)
    ax,ay,s=744,770,5.7; b+=put(ax,ay,athena(N,(25,-85),(-19,-60),head=6,hd1=14),s,True)+staff_px(N,ax+20*s,ay,ay-118*s); hx,hy=606,ay-77*s
    b+=pebble(hx,hy+22,15,CREAM)+line(f"M{f(hx)} {f(hy-4)}V{f(hy-22)}M{f(hx-9)} {f(hy)}v-14M{f(hx+9)} {f(hy)}v-14",3,INK,0.5)
    for i in range(12): x=-10+i*100; k=random.Random(i); c=["#5b3a3a","#3f5566","#6b5a3a","#4a4a5e"][i%4]; b+=path(f"M{x-74} 900C{x-70} 820 {x-36} 806 {x-18} 800V782H{x+18}V800C{x+40} 806 {x+72} 822 {x+76} 900Z",c,INK,5)+oval(x,764+(i%2)*5,27,31,["#3a271c","#c9c3b4","#2b1d17","#6b4a2c"][(i*3)%4],1,f'stroke="{INK}" stroke-width="5"')+line(f"M{x-26} {760+(i%2)*5}q26 10 52 0",4,BRASS_L if i%3 else CREAM)
    return b
def staff_px(T,x,y0,y1,w=9): return path(f"M{f(x)} {f(y0)}V{f(y1)}",stroke=T.l,w=w+5)+path(f"M{f(x)} {f(y0)}V{f(y1)}",stroke=T.d2,w=w)+path(f"M{f(x-10)} {f(y1)}Q{f(x-8)} {f(y1-30)} {f(x)} {f(y1-60)}Q{f(x+8)} {f(y1-30)} {f(x+10)} {f(y1)}Z",T.white,T.l,3.4)
def garland(x0,y0,x1,y1,sag,n=12,s=1.0): return line(f"M{x0} {y0}Q{(x0+x1)/2} {(y0+y1)/2+sag*2} {x1} {y1}",5,"#3f5a34")+"".join(leaf(x,y,a,24*s,8*s,"#5e7d4c",INK,1.6)+circle(x,y,5*s,"#d9604a",1,f'stroke="{INK}" stroke-width="1.6"') for i in range(n) for t in[(i+0.5)/n] for x,y,a in[((1-t)**2*x0+2*t*(1-t)*(x0+x1)/2+t*t*x1,(1-t)**2*y0+2*t*(1-t)*((y0+y1)/2+sag*2)+t*t*y1,40 if i%2 else 130)])
SLEEP=dict(hip=(0,-9),lean=-30,bend=-2,head=34,foot1=(40,0),foot2=(34,0),hand1=(14,-10),hand2=(-12,-4))
def p_horse():
    b=sky(W0,700,[(0,"#070d24",1),(0.7,"#1e3560",1),(1,"#3f5c84",1)])+stars(W0,420,130,6)+moon(150,140,46)+wall(N,-30,700,300,300,2,"#4b5672")+wall(N,820,700,300,330,5,"#4b5672")+wall(N,240,700,620,210,8,"#3d4865")+wall(N,-60,720,150,470,3,"#5a6684")+wall(N,960,720,170,500,4,"#5a6684")
    b+="".join(rect(x,y,w,h,"#ffca6a",0,1,f'stroke="{INK}" stroke-width="4"') for x,y,w,h in((14,330,22,40),(1030,310,22,44)))+campfire(1042,212,1.5)+rect(0,696,W0,200,"#2a3350")+"".join(line(f"M{x} {y}h{a}",3,"#6f86b8",0.5) for x,y,a in((40,740,90),(240,800,120),(700,770,100),(900,820,120),(480,850,90)))
    b+=glow(560,430,520,"#ffb859",0.42)+f'<ellipse cx="560" cy="830" rx="330" ry="26" fill="#070b18" opacity="0.6"/>'+g(horse(N,cut=True,wood="#9a6536"),"translate(188 44) scale(1.44)")+garland(724,216,810,268,60,9,1.2)
    dim=lambda q: q; b+=put(120,842,N.man(SLEEP,front=helm(head_paths(skeleton(SLEEP)),N),beard=False,col="#6b5a86"),4.0)+put(1000,850,N.man(SLEEP,col="#7a6a3a"),4.0,True)
    return b+g(path("M-20 0C-26 -20 26 -20 20 0Z",CLAY,INK,3)+line("M0 0V16M-12 18H12",4),"translate(330 836)")+line("M344 852q30 8 60 -2",7,"#7d1f2f")
def plankpile(T,x,y,s,old=True,n=5): r=random.Random(3); return g("".join(g(rect(-120,-14,240,14,mix(T.d,"#1a120c",0.3) if old else T.d2,2,1,f'stroke="{T.l}" stroke-width="3.4"')+line("M-100 -9q40 5 90 0M10 -5q50 -5 90 0",1.6,T.l,0.6),f"translate({f(r.uniform(-14,14))} {-i*15}) rotate({f(r.uniform(-3,3))})") for i in range(n)),f"translate({x} {y}) scale({s})")
WRIGHT=lambda T: T.man(dict(hip=(0,-49),lean=18,head=-6,foot1=(16,0),foot2=(-14,0),fa2=18,hand1=(30,-66),hand2=(16,-102),hd2=-60,grip="fist"),col="#2f5d7a" if T.name=="colour" else None,mid="",front=g(path("M0 6V-16",stroke=T.l,w=3)+path("M0 6V-16",stroke=T.d2,w=1.8)+path("M-6 -22H8V-13H-6Z",T.d,T.l,0.8),"translate(17 -106) rotate(34)")+path("M22 -66L42 -62",stroke=T.l,w=3)+path("M22 -66L42 -62",stroke=T.gold,w=1.7))
def talker(T,old=True,point=True,**k): return T.rob({**CALM,"lean":2,"hand1":(30,-78) if point else (22,-72),"hd1":-10 if point else -40,"hand2":(14,-58)},beard=old,hair="#d6d2c2" if old and T.name=="colour" else None,**k)
def p_ship():
    b=sky(W0,560,[(0,"#7fb0bd",1),(1,"#f3e7c6",1)])+crag([(620,560),(660,470),(720,420),(900,404),(980,440),(1010,500),(1120,560)],"#c9b48a",3,INK,3.4,"#a08a66","#efe0b8",12)+g(temple(N,8,c="#f8f1df"),"translate(810 402) scale(0.62)")+path(hills(W0,520,14,5),"#9fae92",INK,3)+rect(0,540,W0,70,"#4c93a0")+water(W0,544,60,4,["#cfe8e2","#2f6f78"],30)
    b+=rect(0,606,W0,280,"#e0c79a")+line(f"M0 606H{W0}",4)+"".join(line(f"M{x} {y}l{a} 5",2.4,INK,0.4) for x,y,a in((60,660,60),(260,850,70),(480,840,60),(900,700,60),(760,850,70)))
    b+=f'<ellipse cx="470" cy="776" rx="420" ry="22" fill="#8a6b43" opacity="0.5"/>'+g(galley(N,0.5,"furled",False,0,keel=True,old="#5b4a42",new="#e0aa62"),"translate(470 640) scale(1.3)")
    b+="".join(line(f"M{x} 780L{x+60} 700",9,INK)+line(f"M{x} 780L{x+60} 700",5,WOOD_L) for x in(130,260))+plankpile(N,560,850,0.95)+plankpile(N,330,852,0.9,False,3)
    return b+put(140,842,WRIGHT(N),3.5)+put(960,820,talker(N,True,True,over="#2f5d7a"),3.5,True)+put(780,826,talker(N,False,False,robe="#d9c79c"),3.5)
def beggar(T,**k):
    p={**STEP,"lean":14,"bend":3,"head":8,"hand1":(31,-68),"hd1":0,"hand2":(20,-56),"grip2":"fist"}; S=skeleton(p); return staff(S["wr2"][0]+2,0,-92,T.d2,"knob",T.l)+T.rob(p,robe="#b9a88a" if T.name=="colour" else None,over="#5b3f4a" if T.name=="colour" else None,front=band(head_paths(S),T),hair="#8d8478" if T.name=="colour" else None,crown=lambda H:"",**k)
GUIDE=lambda T,**k: T.rob({**STEP,"head":-2,"hand1":(24,-60),"hand2":(-20,-66),"elbow":1},female=True,robe="#ecdfc4" if T.name=="colour" else None,over="#c9a24a" if T.name=="colour" else None,**k)
def p_oedipus():
    b=sky(W0,560,[(0,"#5a3a52",1),(0.4,"#c9684a",1),(1,"#f8cf86",1)])+glow(300,470,460,"#ffe0a0",0.9)+circle(330,392,74,"#fff0c4")+path(hills(W0,500,22,8),"#a8644a",INK,3)
    c="#a87a5a"; b+=wall(N,-30,600,700,170,2,c)+"".join(wall(N,x,606,96,h,i+3,"#b98a66",26) for i,(x,h) in enumerate(((-40,300),(120,250),(462,250),(640,290))))+gate(N,350,606,130,190,0,"#c99a72","#4a2a1c")
    b+=path("M-20 604H1100V900H-20Z","#c98f5e",INK,4)+path("M300 606H404C440 660 620 700 1100 760V890H420C360 780 260 680 300 606Z","#e3b57e",INK,3.4)+"".join(line(f"M{x} {y}l{a} 7",2.6,INK,0.4) for x,y,a in((60,680,60),(180,780,70),(420,690,50),(560,760,70),(100,850,60),(800,850,80)))
    b+="".join(poly([(x-20,y),(x+30,y),(x+l,y+44),(x+l-90,y+46)],"#5b2f2a",0.35) for x,y,l in((640,836,440),(850,836,420)))+crown_(N,424,668,0.62)+"".join(bird(x,y,s,INK,4) for x,y,s in((620,150,1.4),(700,190,1.1),(780,130,1.2),(880,210,0.9)))+"".join(line(f"M{x} {y}q-6 -30 -20 -40M{x} {y}q2 -34 12 -46M{x} {y}q10 -20 26 -26",3.4,"#6b4a2c") for x,y in((70,740),(960,720),(330,860)))
    return b+put(880,840,rim(GUIDE(N),"#ffe0a0",-0.9,-0.5),5.0)+put(690,842,rim(beggar(N),"#ffe0a0",-0.9,-0.5),5.4)
ORPH=lambda T,look=-1,**k: T.rob({**STEP,"lean":2,"look":look,"head":-4 if look<0 else 0,"hand1":(17,-66),"grip1":"fist","hand2":(-30,-80),"hd2":170,"elbow":1},beard=False,front=lyre(23,-58,1.0,14,T.gold if T.name=="colour" else T.d,T.l,T.white),**k)
EURY=lambda T,**k: T.rob({**CALM,"lean":-8,"bend":-3,"head":-8,"hand1":(31,-84),"hd1":-6,"hand2":(29,-70),"hd2":4},female=True,**k)
def p_orpheus():
    b=rect(0,0,W0,H0,"#fff3c9")+glow(800,250,300,"#ffffff",1)+path(hills(W0,300,20,4),"#8fb0a0")+"".join(line(f"M{x} 330q{a} -40 {a*2} -60",3,"#6d8f6a") for x,a in((760,6),(800,-5),(850,8)))+cave(W0,H0,(806,250,118,158),("#5f5a86","#120f26"),5,6)
    b+=path("M700 400C640 520 380 640 -40 700V900H1120V760C980 620 900 500 880 396Z","#3a3560",INK,4)+"".join(line(f"M{x} {y}l{a} 7",2.8,"#8f88c0",0.5) for x,y,a in((760,470,70),(640,590,90),(820,640,80),(440,720,90),(620,780,100),(860,800,80),(240,790,80)))
    b+=poly([(700,110),(905,110),(1010,900),(420,900)],"#fff0c0",0.10)+glow(806,250,430,"#fff0c0",0.5)
    e=EURY(N,robe="#dfe6ee",over="#9fb0cc",skin="#dfe3ea",hair="#5a5f7a"); x,y,s=300,800,5.6
    b+=glow(x,y-300,330,"#a9b8e8",0.5)+smoke(x-40,y+20,2.0,"#c9d3f2",0.45,5,16)+put(x,y,fade(e,26,-80,-16,-6,((0,1),(0.45,0.92),(1,0.02))),s)+smoke(x+10,y+40,1.7,"#e6ecff",0.5,9,14)
    return b+put(640,770,rim(ORPH(N,over="#a5302a"),"#fff0c0",1.0,-0.5),5.7)
def ico(b,s,dy=0): return g(b,f"translate(0 {dy}) scale({s})")
PLATES=[("tantalus","Tantalus","The water that will not stay","TANTAΛOΣ",p_tantalus,"#1f5f63",lambda: ico(fruit("pom",0,0,1.0,N),0.9,-22)),
 ("prometheus","Prometheus","The gift of fire, and its price","ΠPOMHΘEYΣ",p_prometheus,"#8c3a2a",lambda: campfire(0,24,1.25)),
 ("odysseus","Odysseus","Ten years to get home","OΔYΣΣEYΣ",p_odysseus,"#1f5570",lambda: ico(galley(N,crew=0,oars=False),0.10,18)),
 ("sisyphus","Sisyphus","The stone comes back","ΣIΣYΦOΣ",p_sisyphus,"#7a2630",lambda: boulder(0,0,30,3,"granite",0,edge=INK)),
 ("icarus","Icarus","Between the sun and the sea","IKAPOΣ",p_icarus,"#b0672a",lambda: feather(-30,8,-24,0.72,N)),
 ("charon","Charon","One coin to cross","XAPΩN",p_charon,"#24484a",lambda: obol(0,0,32)),
 ("penelope","Penelope","Woven by day, undone by night","ΠHNEΛOΠH",p_penelope,"#8c2a3a",lambda: ico(loom(N,0.6),0.12,27)),
 ("orestes","Orestes","The vote that ended revenge","OPEΣTHΣ",p_orestes,"#35506b",lambda: urn(N,0,28,0.38)),
 ("trojan-horse","The Trojan Horse","A gift with a door inside","ΔOYPEIOΣ IΠΠOΣ",p_horse,"#2a3a63",lambda: g(horse(N,wheels=False),"translate(-52 -30) scale(0.125)")),
 ("ship-of-theseus","The Ship of Theseus","Every plank is new. Is it the same ship?","ΘHΣEYΣ",p_ship,"#2f6f78",lambda: plankpile(N,0,22,0.26,False,4)),
 ("oedipus","Oedipus","The gates close behind him","OIΔIΠOYΣ",p_oedipus,"#8f4527",lambda: crown_(N,0,24,0.72)),
 ("orpheus","Orpheus","Do not look back","OPΦEYΣ",p_orpheus,"#443a78",lambda: lyre(0,18,1.5,0,BRASS,INK,CREAM))]
# =============== STORY MOMENTS IN VASE TECHNIQUE ===============
G=1018
def vase(T,body,seed=1,w=1200,gy=G):
    """Panel in one of three Attic techniques, with an ornament band above and a key band below the ground line."""
    dk=GLOSS if T.name!="white" else T.l
    if T.name=="red": u,d=rad([(0,"#2a1d16",1),(1,GLOSS,1)],0.5,0.42,0.75); bg=d+rect(0,0,w,1200,u)+speckle(w,1200,seed,120,["#d0713a","#5a3422"],(0.8,2.2),(0.06,0.2)); b1,b2=T.d,GLOSS
    else: hi,lo=(("#e2935a","#c06a35") if T.name=="black" else ("#f8efda","#e3d3b0")); u,d=rad([(0,hi,1),(1,lo,1)],0.5,0.42,0.8); bg=d+rect(0,0,w,1200,u)+speckle(w,1200,seed,170,["#8a3f1c","#5a2a14","#f6d0a4"] if T.name=="black" else ["#8a6b3c","#a8432c","#6e5233"],(0.8,2.8),(0.08,0.26)); b1,b2=dk,(CLAYC if T.name=="black" else "#f0e5cc")
    top=rect(0,0,w,34,dk)+palmettes(34,44,w-68,70,b1 if T.name!="red" else T.d,T.red if T.name!="red" else T.d2,n=round(w/110))+rect(0,122,w,7,b1) if T.name!="black" else rect(0,0,w,34,dk)+tongues(34,34,w-68,64,[T.red,GLOSS],line=GLOSS)+rect(0,106,w,7,GLOSS)
    bot=rect(0,gy+14,w,7,b1)+rect(0,gy+28,w,96,b2 if T.name!="red" else GLOSS)+meander(34,gy+42,w-68,68,b1,n=round(w/88),th=9)+rect(0,gy+128,w,60,dk)
    return bg+clip(f"M36 {113 if T.name=='black' else 129}H{w-36}V{gy+15}H36Z",body)+top+bot+rect(0,0,34,1200,dk)+rect(w-34,0,34,1200,dk)+(rect(38,34,3,gy+94,b1)+rect(w-41,34,3,gy+94,b1) if T.name!="black" else "")
def names(T,*L): return "".join(inscribe(s,x,y,h,T.white if T.name=="red" else T.l if T.name=="white" else GLOSS,dy=dy) for s,x,y,h,dy in[(q+(0,))[:5] for q in L])
def ros(T,P,r=15): return "".join(rosette(x,y,r,T.red if T.name!="red" else T.d2) for x,y in P)
def sea(T,y,rows=3,s=40,x0=40,x1=1160): return waves(x0,x1,y,s,T.water if T.name!="black" else GLOSS,rows)
def rockv(T,P,seed=1): return crag(P,T.stone if T.name!="black" else GLOSS,seed,T.l,4.5,mix(T.stone,T.l,0.35),mix(T.stone,T.white,0.3),16) 
def lion(H,T):
    """Lion scalp worn as a hood, for Heracles."""
    c,a=H["c"],H["a"]; Q=lambda P:[add(c,rot(q,a)) for q in P]; m="#c9923f" if T.name in("colour","white") else T.red
    return path(sm(Q([(7.5,-3.6),(8.6,-7.4),(4,-10.6),(0,-11.6),(-2.6,-14),(-5,-10.8),(-8.6,-8),(-9.6,0),(-10.6,8),(-9,16),(-4,18),(-3.4,10),(-5,4),(-4,-1),(1,-3.4)])),m,T.l,T.w*1.2)+circle(*Q([(4.4,-6.6)])[0],0.9,T.l)+path(sm(Q([(7.6,-4),(6.4,-2.4),(5.4,-4),(4.2,-2.4),(3,-3.8)]),False),stroke=T.white,w=1.1)+"".join(path(sm(Q([(-9+i*0.4,-4+i*5),(-13,-2+i*5),(-12,1+i*5)]),False),stroke=T.l,w=0.6) for i in range(4))
def hermes(T,lead=False,look=1):
    p=dict(hip=(0,-51),lean=4,look=look,foot1=(13,0),foot2=(-13,0),fa2=18,hand1=(24,-70),hand2=(-15,-50),grip="fist",grip2="open"); S=skeleton(p); H=head_paths(S,False,False); hc=T.d if T.name!="red" else T.d2
    return T.man(p,beard=False,front=petasos(H,hc,T.l)+staff(S["wr1"][0]+1,-52,-96,T.d2 if T.name!="black" else GLOSS,"herald",T.l,lean=3)+"".join(wing(add(S["an"+k],(-1.5,-2)),0.2,T.white,T.l,T.white,T.white,1,10,5) for k in "12"))
def rope(P,c,w=7,ln=None): d=smooth(P,False,0.8); return (path(d,stroke=ln,w=w+4) if ln else "")+path(d,stroke=c,w=w)
KING=lambda T,p,**k: T.rob({**SEAT,**p},seated=True,**k)
def crownh(H,T): c,a=H["c"],H["a"]; Q=lambda P:[add(c,rot(q,a)) for q in P]; return path("M"+"L".join(f"{f2(x)} {f2(y)}" for x,y in Q([(5.4,-4),(6.6,-10),(3.4,-7.6),(1.4,-12),(-1,-8),(-4,-11.4),(-5,-6),(-8,-7),(-6.6,-1)]))+"Z",T.gold,T.l,T.w*1.2)
# 1 Tantalus (red-figure)
def m_tan1(T): return g(bough(T,3,6,560,bend=60),"translate(1120 190) scale(1.15)")+put(440,1120,T.man(dict(hip=(0,-52),lean=0,head=-16,hand1=(20,-60),hand2=(-14,-56),foot1=(7,0),foot2=(-8,0))),7.4)+rect(41,520,1118,500,T.bg,0,0.62)+sea(T,520,8,52)+names(T,("TANTAΛOΣ",230,220,40))
def m_tan2(T):
    b=put(520,G,T.man(dict(hip=(-8,-42),lean=64,bend=5,head=-8,hand1=(30,-22),hd1=60,hand2=(26,-20),hd2=70,foot1=(12,0),foot2=(-22,0),fa2=14)),7.0)+g(bough(T,3,6,520,bend=40),"translate(1120 180) scale(1.05)")
    r=random.Random(4); return b+"".join(path(f"M{x} {G+8}l{f(r.uniform(-20,20))} -26l{f(r.uniform(-24,24))} -22M{x} {G-12}l{f(r.uniform(20,40))} -10",stroke=T.d,w=4) for x in range(90,1150,74))+oval(800,G-6,90,12,T.d)+oval(800,G-8,64,7,T.bg)+"".join(path(f"M{x} {G-150}v70m-12 -16l12 18l12 -18",stroke=T.white,w=5) for x in(760,810,860))+names(T,("TANTAΛOΣ",330,420,40))
def m_tan3(T): return put(430,G,T.man(dict(hip=(0,-56),lean=4,head=-26,hand1=(20,-116),hd1=-74,hand2=(10,-114),hd2=-80,foot1=(6,-5),foot2=(-7,-5),fa1=38,fa2=38)),6.5)+g(bough(T,3,6,560,bend=-60),"translate(1120 330) rotate(12) scale(1.1)")+gust(560,430,1.4,T.white,0.95,5)+gust(700,560,1.1,T.white,0.8,5)+sea(T,G-20,1,36)+names(T,("TANTAΛOΣ",280,250,38))
# 2 Prometheus (black-figure)
def m_pro1(T):
    b=rockv(T,[(41,G),(41,470),(130,440),(280,450),(360,520),(380,640),(470,720),(560,860),(640,G)],3)+g(temple(T,6),"translate(180 430) scale(1.5)")
    p=dict(hip=(0,-49),lean=10,foot1=(18,0),foot2=(-14,-10),fa2=20,hand1=(30,-84),hand2=(-20,-62),grip="fist"); b+=put(600,820,T.man(p,mid=""),5.6)+fennel(T,600+31*5.6,820-60*5.6,1.35,10)
    return b+put(980,G,T.man(dict(hip=(0,-51),lean=-4,head=-14,hand1=(28,-88),hd1=-40,hand2=(27,-76),hd2=-30,foot1=(9,0),foot2=(-9,0)),beard=False),5.0,True)+put(1100,G,T.rob({**CALM,"head":-10,"hand1":(27,-80),"hd1":-40},female=True),4.8,True)+names(T,("ΠPOMHΘEYΣ",640,190,36))
def m_pro2(T):
    p=dict(hip=(0,-34),lean=2,head=18,foot1=(26,0),foot2=(18,0),hand1=(-20,-62),hand2=(-22,-58),elbow=-1,grip="fist"); return column(T,350,G,760,52)+put(430,G,rect(-12,-28,30,28,T.d,extra=f'stroke="{T.l}" stroke-width="0.8"')+T.man(p)+chain([(-21,-60),(-6,-58),(8,-54),(14,-46)],2.1,T.white,T.l)+chain([(22,-4),(6,-10),(-14,-14)],2.1,T.white,T.l),6.6)+put(880,600,eagle(0,0,1,T.d,T.l,T.white,T.acc),6.6,True)+ros(T,[(200,300),(1080,860),(700,880)])+names(T,("ΠPOMHΘEYΣ",560,176,34))
def column(T,x,y,h,w): c=T.white; ln=GLOSS if T.name!="white" else T.l; return SA.column(x,y,h,w,T.d if T.name!="red" else T.d,T.l,c) if T.name!="colour" else SA.column(x,y,h,w,WOOD,INK,CREAM)
def m_pro3(T):
    p=dict(hip=(0,-48),lean=6,head=-16,foot1=(20,0),foot2=(-18,0),fa2=16,hand1=(30,-92),hd1=-28,hand2=(-2,-86),grip="fist"); S=skeleton(p); h=S["wr1"]
    b=put(300,G,T.man(p,front=g(bow(T,0,0,1.0),f"translate({f2(h[0])} {f2(h[1])}) rotate(-24)")+lion(head_paths(S),T)),6.4)+arrow_(T,520,390,690,320,6)+put(790,318,g(eagle(0,0,1,T.d,T.l,T.white,T.acc),"rotate(24)"),3.7,True)
    return b+rockv(T,[(1160,G),(1160,420),(1090,470),(1050,620),(1070,800),(1000,G)],5)+put(930,G,T.man(dict(hip=(0,-51),lean=-4,head=-8,hand1=(26,-88),hd1=-40,hand2=(-20,-54),foot1=(9,0),foot2=(-9,0))),6.0,True)+chain([(770,490),(760,560),(790,620)],13,T.white,T.l)+chain([(1050,700),(1070,780),(1040,850)],13,T.white,T.l)+chain([(620,1004),(700,1010),(800,1000)],13,T.white,T.l)+names(T,("HPAKΛHΣ",250,240,36),("ΠPOMHΘEYΣ",1000,360,30))
# 3 Odysseus (red-figure)
def m_ody1(T):
    p=dict(hip=(0,-32),lean=16,bend=3,head=6,foot1=(24,0),foot2=(15,0)); c=head_paths(skeleton(p))["c"]; p.update(hand1=(c[0]+5,c[1]+9),hd1=-110,hand2=(22,-36)); return sea(T,900,3,36,700,1160)+rockv(T,[(41,G),(41,760),(180,730),(300,800),(560,800),(690,850),(760,G)],6)+put(560,980,T.rob(p,seated=True),6.4)+put(250,900,T.rob({**CALM,"hand1":(26,-76),"hd1":0},female=True),6.0)+line("M760 620H1140",3,T.d)+"".join(bird(x,y,1.6,T.white,5) for x,y in((860,420),(960,370),(1040,450)))+names(T,("KAΛYΨO",230,250,36),("OΔYΣΣEYΣ",640,430,36))
def m_ody2(T):
    p=dict(hip=(0,-30),lean=-10,head=-20,foot1=(28,0),foot2=(20,0),hand1=(22,-44),hand2=(16,-52),grip="fist"); s=9.4; H=head_paths(skeleton(p)); q=add(H["c"],rot((4,-2.2),H["a"])); ex,ey=930-q[0]*s,G-60+q[1]*s
    b=rockv(T,[(1160,G),(1160,700),(1080,730),(1010,G-70),(820,G-70),(800,G)],4)+put(930,G-60,giant(T,p),s,True)+put(930-24*s,G-60-44*s,g(path("M-8 0C-10 -10 10 -10 8 0ZM-2 0V7M-5 8H5",T.white,T.l,0.6),"rotate(-24)"),7)
    b+=path(f"M70 {f(ey+150)}L{f(ex-14)} {f(ey+6)}",stroke=T.l,w=34)+path(f"M70 {f(ey+150)}L{f(ex-40)} {f(ey+10)}",stroke=T.d2,w=24)+poly([(ex-52,ey-2),(ex-4,ey+3),(ex-48,ey+24)],T.white)+"".join(line(f"M{x} {f(ey+150-(x-70)*0.265)}l24 -8",3,T.l) for x in(150,240,330,420))
    m=dict(hip=(0,-50),lean=10,foot1=(18,0),foot2=(-18,0),fa2=20,hand1=(14,-104),hd1=-60,hand2=(4,-106),hd2=-80); return b+"".join(put(x,G,T.man(m,beard=i!=1),4.9+i*0.25) for i,x in enumerate((160,300,440)))+names(T,("ΠOΛYΦHMOΣ",900,190,34),("OYTIΣ",300,230,40))
def m_ody3(T): return "".join(circle(random.Random(i).uniform(60,1140),random.Random(i+99).uniform(150,620),random.Random(i+7).uniform(1.4,3.4),T.white,0.8) for i in range(70))+constel("bear",190,230,2.0,T.white)+constel("pleiades",820,270,2.2,T.white)+g(raft(T),"translate(600 850) scale(2.3) rotate(-4)")+put(480,820,T.man(dict(hip=(0,-30),lean=-4,head=-20,foot1=(26,0),foot2=(20,0),hand1=(24,-44),hand2=(-24,-40),grip="fist"),front=path("M-26 -44L-44 8",stroke=T.l,w=3.4)+path("M-26 -44L-44 8",stroke=T.d2,w=2)),4.6)+sea(T,880,3,54)+names(T,("OΔYΣΣEYΣ",270,520,34))
# 4 Sisyphus (white-ground)
def hillw(T,P,seed): return crag(P,mix(T.stone,T.red,0.18),seed,T.l,5,mix(T.stone,T.l,0.4),T.white,26)
def m_sis1(T): S=slope(60,G+10,24); return hillw(T,[(40,G+16),S(0),S(560,-4),S(1220,0),(1165,G+16)],3)+on_slope(S(300),24,5.4,stoneman(T,38,0.1,0.5,"limestone"))+names(T,("ΣIΣYΦOΣ",330,300,42))+ros(T,[(180,520),(1020,210)])
def m_sis2(T):
    S=slope(20,G+10,33); p=dict(hip=(0,-46),lean=26,head=-30,hand1=(30,-86),hd1=-50,hand2=(26,-96),hd2=-60,foot1=(12,0),foot2=(-22,0),fa2=22); return hillw(T,[(40,G+16),S(20),S(560,-4),S(980,0),S(1090,40),(1165,560),(1165,G+16)],5)+on_slope(S(560),33,4.8,T.man(p))+boulder(790,330,150,3,"limestone",20,edge=T.l,ew=4)+"".join(path(f"M{790+178*math.cos(a)} {330+178*math.sin(a)}A178 178 0 0 0 {790+178*math.cos(a-0.5)} {330+178*math.sin(a-0.5)}",stroke=T.red,w=5) for a in(-0.5,-1.4,-2.5))+names(T,("ΣIΣYΦOΣ",270,180,40))
def m_sis3(T):
    S2=lambda u,v=0:(60+u*math.cos(0.30),640+u*math.sin(0.30)+v); return hillw(T,[(40,G+16),(40,660),S2(10),S2(400,-4),S2(900),(1000,960),(1165,985),(1165,G+16)],7)+put(400,756,T.man(dict(hip=(0,-51),lean=0,head=14,a1=(-16,12),a2=(16,20),foot1=(16,5),foot2=(-15,-4),fa2=20)),5.4)+boulder(1030,850,112,3,"limestone",70,edge=T.l,ew=4)+"".join(line(f"M{a} {c}l-56 -18",4.5,T.red,0.85) for a,c in((890,790),(880,840),(900,740)))+names(T,("ΣIΣYΦOΣ",760,260,40))+ros(T,[(200,300)])
# 5 Icarus (black-figure)
def m_ica1(T):
    p={**SEAT,"lean":14,"head":8,"hand1":(30,-58),"hd1":-10,"hand2":(28,-50),"hd2":0}; b=put(330,G,rect(-14,-26,30,26,T.d,extra=f'stroke="{T.l}" stroke-width="0.8"')+T.rob(p,seated=True),6.8)+put(840,G,T.man(dict(hip=(0,-52),lean=0,head=6,look=-1,hand1=(26,-90),hd1=-20,hand2=(-24,-80),hd2=190,foot1=(8,0),foot2=(-6,0)),beard=False,mid=daedal_wing(T,(-3,-74),1.05,ang=-62)),6.4)
    return b+path(f"M590 {G}H680L670 {G-60}H600Z",T.red,T.l,4)+"".join(feather(600+i*20,G-60-i%2*8,-70+i*14,0.8,T) for i in range(5))+hydria(1080,G,3.6,T.d,T.l,T.acc)+names(T,("ΔAIΔAΛOΣ",300,330,34),("IKAPOΣ",980,250,38))+ros(T,[(1090,520),(130,200)])
def sunv(T,x,y,r): return rays_(x,y,r*1.2,r*2.1,18,T.red,0.9,7)+circle(x,y,r,T.gold,1,f'stroke="{T.d}" stroke-width="6"')+circle(x,y,r*0.72,"none",1,f'stroke="{T.d}" stroke-width="3"')
def m_ica2(T): return sunv(T,1010,270,60)+put(300,940,flyer(T,True),4.0)+put(690,740,flyer(T,False),3.9)+sea(T,900,3,40)+names(T,("ΔAIΔAΛOΣ",560,800,30),("IKAPOΣ",930,600,34))
def m_ica3(T):
    leg=T.man(dict(hip=(0,-52),lean=0,foot1=(10,-8),foot2=(-12,4),fa1=30,fa2=40),beard=False); b=sunv(T,220,290,56)+clip("M0 0H1200V852H0Z",put(560,940,g(leg,"rotate(176 0 -30)"),6.4)); return b+put(880,640,flyer(T,True),3.3,True)+rect(41,850,1118,170,"#c97443")+sea(T,850,4,44)+"".join(path(f"M{480-i*30} {836-i*4}q-20 -{40+i*22} -{44+i*20} -{50+i*16}M{640+i*30} {836-i*4}q20 -{40+i*22} {44+i*20} -{50+i*16}",stroke=T.white,w=5) for i in range(3))+feathers(T,[(330,700),(420,580),(760,700),(250,620),(700,560),(980,800)],5)+names(T,("IKAPOΣ",560,430,38),("ΔAIΔAΛOΣ",900,190,28))
# 6 Charon (white-ground)
def reeds(T,x,y,n=7,seed=1): r=random.Random(seed); return "".join(path(f"M{f(x+i*16)} {y}Q{f(x+i*16+r.uniform(-14,14))} {f(y-90)} {f(x+i*16+r.uniform(-30,30))} {f(y-r.uniform(150,230))}",stroke=T.leaf,w=5) for i in range(n))
def m_cha1(T):
    p=dict(hip=(0,-44),lean=34,bend=4,head=-8,foot1=(16,0),foot2=(-14,0),hand1=(33,-52),hd1=10,hand2=(-20,-60),grip2="fist"); pole=lambda c,w: path("M-21 -104L-21 -2",stroke=c,w=w)
    return put(300,G,soul(T,1,1.0,True,2),6.0)+obol(300+29*6,G-68*6,28,"#d8d8d0",T.l)+put(870,G-30,ferry(T),5.0)+put(910,G-56,pole(T.l,3)+pole(T.d2,1.8)+T.man(p,hair="#8c8478",front=petasos(head_paths(skeleton(p)),T.d,T.l)),5.4,True)+sea(T,G-44,2,34,560,1160)+reeds(T,70,G,8)+names(T,("XAPΩN",800,300,42),("ΨYXH",280,360,34))
def m_cha2(T): x,y,s=600,820,5.7; return put(x-25*s,y-6*s,charon(T),s*0.95)+put(x+8*s,y-4*s,soul(T,1,0.8,False,2),s)+put(x+28*s,y-4*s,soul(T,1,0.74,True,6),s)+put(x,y,ferry(T),s)+sea(T,858,3,46)+names(T,("XAPΩN",250,240,42))
def m_cha3(T): return sea(T,560,3,26,41,1160)+put(860,540,g(charon(T),"translate(-24 -6)")+ferry(T),2.5)+path(f"M41 {G+14}V760Q400 700 700 740T1160 760V{G+14}Z",mix(T.bg,T.d2,0.3),T.l,4)+"".join(put(x,y,soul(T,1,1,i in(1,3,5),i),s,i in(2,)) for i,(x,y,s) in enumerate(((180,900,3.6),(330,890,3.8),(980,900,3.6),(480,960,4.6),(150,1000,4.8),(700,990,5.0),(880,1000,4.6))))+reeds(T,1020,G+8,8,4)+names(T,("XAPΩN",610,270,36))
# 7 Penelope (red-figure)
CUP=lambda T: path("M-10 -4C-8 6 8 6 10 -4ZM0 3V10M-5 11H5",T.white,T.l,0.7)
def suitor(T,s=0,**k): p={**CALM,"hand1":(24,-82),"hd1":-20,"grip1":"open","hand2":(16,-60),"grip2":"fist"}; S=skeleton(p); return T.rob(p,back=staff(18,0,-100,T.d2,"knob",T.l),front=g(CUP(T),f"translate({f2(S['wr1'][0]+8)} {f2(S['wr1'][1]-5)}) scale(0.8)") if s else "",beard=bool(s),**k)
def m_pen1(T): return g(loom(T,0.8,h=500),f"translate(800 {G}) scale(1.45)")+put(500,G,PEN(T,(31,-84),(30,-70),-4),6.6)+put(170,G,suitor(T,1),5.8)+names(T,("ΠHNEΛOΠH",460,190,38),("MNHΣTHP",190,350,30))
def m_pen2(T): return g(loom(T,0.42,True,h=500),f"translate(440 {G}) scale(1.45)")+put(780,G,PEN(T,(31,-76),(29,-60),10),6.6,True)+lampstand(T,1050,G,500,False)+put(1050,G-505,torch(T,0,14,0,3.0),1.0)+circle(1040,230,40,T.white)+circle(1058,220,36,T.bg)+names(T,("ΠHNEΛOΠH",790,186,38))
def m_pen3(T): return g(loom(T,0.5,True,h=500),f"translate(270 {G}) scale(1.2)")+put(530,G,PEN(T,(31,-76),(29,-60),6,look=-1),6.0,True)+put(800,G,T.rob({**CALM,"hand1":(24,-86),"hd1":-50,"hand2":(-28,-72),"hd2":180},female=True,over=T.d),5.4)+put(1030,G,suitor(T,0),5.8,True)+names(T,("ΠHNEΛOΠH",560,280,36),("ΔMΩH",800,370,28),("MNHΣTHP",1010,310,28))
# 8 Orestes (red-figure)
def m_ore1(T):
    p=dict(hip=(0,-46),lean=22,head=-6,look=-1,foot1=(24,0),foot2=(-26,0),fa2=26,hand1=(28,-62),hand2=(-22,-92),grip="fist"); return put(840,G,T.man(p,beard=False),6.2)+path(f"M1010 {G}H1140V{G-150}H1010ZM996 {G-150}H1154V{G-180}H996Z",T.d,T.l,5)+put(420,G,fury(T,True,"torch"),5.8)+put(190,G-20,fury(T,True,"snake",flap=10),5.4)+names(T,("OPEΣTHΣ",850,270,38),("EPINYEΣ",330,190,34))
def m_ore2(T):
    b=path(f"M430 {G-260}H770V{G-232}H430ZM470 {G-232}H510V{G}H470ZM690 {G-232}H730V{G}H690Z",T.d,T.l,5)+urn(T,520,G-262,1.0,T.d)+urn(T,682,G-262,1.0,T.white)
    b+=put(250,G,SUP(T),6.0)+put(900,G,athena(T,(33,-94),(-19,-60),head=6,hd1=16),6.6,True)+staff_px(T,900+19*6.6,G,G-122*6.6)+"".join(pebble(x,y,15,c,T.l) for x,y,c in((682,G-450,T.white),))
    b+="".join(pebble(x+(i%2)*32,G-150+(i//2)*34,13,c,T.white if c==GLOSS else T.l) for x,c in((534,GLOSS),(634,T.white)) for i in range(6)); return b+names(T,("AΘHNA",880,190,38),("OPEΣTHΣ",240,300,34))
def m_ore3(T): k=lambda x,s,a: put(x,G,T.rob({**STEP,"hand1":(26,-86),"hand2":(20,-60),"grip":"fist"},female=True,over=T.red,back=wing((-3,-74),0.5,T.d,T.l,T.acc,T.white,ang=-10,n=5),front=torch(T,27,-80,8,0.72),crown=lambda H: snakes(H,T,4)),s); return k(190,5.6,0)+k(470,5.8,1)+put(780,G,athena(T,(26,-70),(-20,-60),**{k_:v for k_,v in STEP.items()}),6.4)+staff_px(T,780+27*6.4,G,G-120*6.4)+rockv(T,[(990,G),(1010,880),(1070,800),(1160,780),(1160,G)],3)+names(T,("EYMENIΔEΣ",330,240,36),("AΘHNA",800,180,36))
# 9 Trojan horse (black-figure)
def shipv(T,x,y,s,**k): return g(galley(T,crew=4,**k),f"translate({x} {y}) scale({s})")
def m_hor1(T): return shipv(T,960,620,0.5,sailc=T.white)+waves(740,1160,644,22,GLOSS,2)+shipv(T,960,340,0.3,sailc=T.white)+waves(820,1110,352,14,GLOSS,1)+g(horse(T),f"translate(90 {G-540*1.3}) scale(1.3)")+path(f"M900 {G}L960 860L1040 {G}Z",T.red,T.l,4)+path(f"M1010 {G}L1070 880L1140 {G}Z",T.d,T.l,4)+names(T,("ΔOYPEIOΣ IΠΠOΣ",290,176,30))
def m_hor2(T):
    pull=dict(hip=(0,-46),lean=28,head=-8,foot1=(20,0),foot2=(-24,0),fa2=26,hand1=(22,-72),hand2=(16,-66),grip="fist"); b=wall(T,1080,G,90,640,3,GLOSS)+gate(T,1000,G,150,400,0.9)+g(horse(T)+garland(312,150,412,162,44,9,1.0),f"translate(46 {G-540*1.1}) scale(1.1)")
    R=lambda c,w: path(f"M540 950L620 {G-250}L{640+22*4.6} {G-72*4.6}L{815+22*4.6} {G-72*4.6}",stroke=c,w=w); return b+"".join(put(x,G,T.man(pull,beard=i==0),4.6) for i,x in enumerate((640,815)))+R(T.white,9)+names(T,("TPΩEΣ",750,470,40))
def m_hor3(T):
    b=wall(T,900,G,260,560,4,GLOSS)+gate(T,960,G,170,400,1.0)+circle(1010,250,50,T.white)+g(horse(T,hatch=True),f"translate(70 {G-540*1.45}) scale(1.45)")+rope([(420,790-20),(424,880),(418,960)],T.white,7,T.l)
    c=dict(hip=(0,-46),lean=4,head=-10,hand1=(4,-108),hand2=(6,-100),foot1=(10,-14),foot2=(2,0),grip="fist"); H=lambda p: helm(head_paths(skeleton(p),False,False),T); w={**STEP,"hand1":(24,-72),"grip":"fist"}
    return b+put(415,G-20,T.man(c,front=H(c),beard=False),3.6)+put(640,G,T.man(w,front=H(w)+SPEAR(T,25,0,-104),mid=circle(14,-60,17,T.red,1,f'stroke="{T.l}" stroke-width="0.8"')),4.4)+put(790,G,T.man({**STEP,"hand1":(28,-86),"grip":"fist"},front=torch(T,29,-80,10,0.8)),4.4)+names(T,("OΔYΣΣEYΣ",905,400,32))
# 10 Ship of Theseus (black-figure)
def m_the1(T): return shipv(T,570,760,1.25,stripe=None,sailc="#3a2419")+put(1060,660,dolphin(T),0.8)+waves(40,1160,820,48,GLOSS,3)+names(T,("ΘHΣEYΣ",190,300,38),("KPHTH",1010,300,34))
def dolphin(T): return g(path(sm([(-90,20),(-40,-30),(20,-40),(70,-14),(104,2),(74,10),(40,14),(0,10),(-50,26)]),T.d,T.l,3)+path("M-86 20L-130 0L-118 30L-134 58L-84 30ZM0 -38L-20 -70L34 -36Z",T.d,T.l,3)+circle(66,-8,4,T.l)+path("M-50 14Q10 -4 84 6",stroke=T.l,w=2.6),"rotate(-24) scale(0.9)")
def m_the2(T): return g(galley(T,0.45,"furled",False,0,keel=True,old=GLOSS,new="#a8552a"),f"translate(660 {G-140}) scale(1.36)")+put(190,G,WRIGHT(T),5.4)+plankpile(T,1010,G-4,0.8)+names(T,("ΘHΣEYΣ",240,260,38))
def m_the3(T):
    b=g(galley(T,1.0,"none",False,0,mast=False,keel=True,old=GLOSS,new="#a8552a"),"translate(600 400) scale(1.1)")
    return b+line(f"M41 {520}H1159",5,GLOSS)+g(galley(T,0.0,"none",False,0,mast=False,keel=True,old=GLOSS),f"translate(600 {G-96}) scale(0.94)")+put(180,G,talker(T,True,True),4.4)+put(1020,G,talker(T,False,True),4.4,True)+names(T,("NEA",180,240,34),("ΠAΛAIA",600,660,34))
# 11 Oedipus (red-figure)
def m_oed1(T): p={"hand1":(26,-62),"grip":"fist","hand2":(18,-44),"head":2}; q={**CALM,"lean":10,"head":-4,"hand1":(32,-84),"hd1":-10,"hand2":(-12,-54),"grip2":"fist"}; return put(300,G,throne(-2,0,T.d,T.l,T.white,T.acc)+KING(T,p,crown=lambda H: crownh(H,T),front=staff(28,0,-98,T.d2,"lotus",T.l)),6.6)+put(820,G,T.rob(q,back=staff(-13,0,-88,T.d2,"none",T.l),hair=T.white,front=band(head_paths(skeleton(q)),T),crown=lambda H:""),6.6,True)+column(T,1080,G,760,56)+names(T,("OIΔIΠOYΣ",300,250,38),("TEIPEΣIAΣ",790,260,34))
def m_oed2(T):
    p={**CALM,"lean":4,"head":-14,"hand1":(33,-80),"hd1":-20,"hand2":(29,-64),"hd2":10}; return column(T,150,G,800,56)+column(T,470,G,800,56)+rect(84,G-830,452,40,T.d,extra=f'stroke="{T.l}" stroke-width="4"')+gate(T,310,G,210,480,0.8)+put(640,G,T.rob(p,front=band(head_paths(skeleton(p)),T),crown=lambda H:""),6.8)+g(crown_(T,0,0,1.5),f"translate(960 {G-4}) rotate(14)")+names(T,("OIΔIΠOYΣ",780,260,40))+ros(T,[(1080,460)])
def m_oed3(T): return wall(T,41,G,420,470,2)+wall(T,41,G,120,640,3)+wall(T,370,G,100,600,5)+gate(T,266,G,170,330,0.0)+put(930,G,GUIDE(T),6.0)+put(690,G,beggar(T),6.4)+names(T,("OIΔIΠOYΣ",660,250,36),("ANTIΓONH",970,320,32))
# 12 Orpheus (white-ground)
def m_orp1(T): return put(830,G,throne(-2,0,T.d,T.l,T.white,T.acc)+KING(T,{"hand1":(18,-34),"hand2":(27,-58),"grip2":"fist","head":6},crown=lambda H: polos(H,T.red,T.l),back=staff(28,0,-104,T.l,"bident",T.l)),6.2,True)+put(1060,G,T.rob({**CALM,"hand1":(18,-82),"hd1":-70},female=True,over=T.gold,crown=lambda H: polos(H,T.gold,T.l)),6.0,True)+put(300,G,T.rob({**CALM,"lean":-2,"head":-14,"hand1":(20,-70),"hd1":-60,"hand2":(24,-66),"hd2":-80},beard=False,front=lyre(25,-66,1.1,12,T.d,T.l,T.white)),6.4)+line("M500 470q30 -30 60 0t60 0M490 540q30 -30 60 0t60 0",5,T.red)+names(T,("OPΦEYΣ",300,240,38),("AIΔHΣ",800,280,34),("ΦEPΣEΦONH",1000,190,28))
def m_orp2(T): p={**STEP,"head":-6,"hand1":(20,-70),"grip":"fist","hand2":(16,-60)}; return path(f"M41 {G+14}V{G-10}L1160 {G-170}V{G+14}Z",mix(T.bg,T.d2,0.35),T.l,4)+put(890,G-132,T.rob(p,beard=False,front=lyre(24,-62,1.0,14,T.d,T.l,T.white)),6.0)+put(540,G-82,T.rob({**STEP,"head":10,"hand1":(26,-66),"hd1":0},female=True,over=T.water,skin=T.white),5.8)+put(230,G-38,hermes(T),5.8)+names(T,("OPΦEYΣ",930,190,36),("EYPYΔIKH",540,270,32),("EPMHΣ",230,340,32))
def m_orp3(T):
    e=EURY(T,over=T.water,skin=T.white); return smoke(330,G-10,2.3,"#8fa3a8",0.5,4,14)+put(330,G,fade(e,26,-80,-16,-4,((0,1),(0.5,0.95),(1,0.05))),6.4)+put(850,G,ORPH(T),6.6)+names(T,("EYPYΔIKH",310,240,34),("OPΦEYΣ",850,220,38))+ros(T,[(600,260),(1090,400)])
MOMENTS=[
 ("tantalus",RF,[("stands","The lake reaches his chin",m_tan1),("bends","He bends to drink and the ground is dry",m_tan2),("reaches","He reaches, and the wind lifts the branch",m_tan3)]),
 ("prometheus",BF,[("theft","Fire comes down from Olympus in a fennel stalk",m_pro1),("bound","The eagle returns every day",m_pro2),("released","Heracles shoots the eagle",m_pro3)]),
 ("odysseus",RF,[("calypso","Seven years on Calypso's island, looking at the sea",m_ody1),("cyclops","Nobody and the Cyclops",m_ody2),("raft","Alone on a raft, steering by the Bear",m_ody3)]),
 ("sisyphus",WG,[("pushes","Up the slope with both hands",m_sis1),("slips","Just before the top, the stone turns",m_sis2),("follows","He walks down after it",m_sis3)]),
 ("icarus",BF,[("workshop","Feathers, thread and wax",m_ica1),("flight","Not too low, not too high",m_ica2),("sea","The sea that took his name",m_ica3)]),
 ("charon",WG,[("fare","The coin for the ferryman",m_cha1),("crossing","Across the dark river",m_cha2),("waiting","Those who are left on the bank",m_cha3)]),
 ("penelope",RF,[("day","By day she weaves while the suitors wait",m_pen1),("night","By torchlight she undoes it",m_pen2),("found-out","In the fourth year a maid tells",m_pen3)]),
 ("orestes",RF,[("pursued","The Furies follow",m_ore1),("vote","Equal votes, and Athena's",m_ore2),("kindly-ones","The Furies are given a home",m_ore3)]),
 ("trojan-horse",BF,[("offering","The ships sail away",m_hor1),("hauled-in","The Trojans pull it in themselves",m_hor2),("night","At night the door opens",m_hor3)]),
 ("ship-of-theseus",BF,[("to-crete","Under a dark sail to Crete",m_the1),("repair","A rotten plank out, a sound one in",m_the2),("two-ships","New ship above, old planks below",m_the3)]),
 ("oedipus",RF,[("tiresias","The blind man tells the king",m_oed1),("blind","The king has seen enough",m_oed2),("exile","The road away from Thebes",m_oed3)]),
 ("orpheus",WG,[("song","A song for Hades and Persephone",m_orp1),("way-up","Do not turn round",m_orp2),("look","He turns",m_orp3)])]
# =============== BACKGROUNDS: art right and form left (desktop), art top and form bottom (mobile) ===============
def wgrad(w,y,h,S): u,d=lin(S); return d+rect(0,y,w,h-y,u)
def s_tantalus(w,h,D):
    hz,fx,s=(560,1370,6.0) if D else (800,470,6.0); b=sky(w,hz+4,[(0,"#0a2a32",1),(0.6,"#2f6f6d",1),(1,"#e8c78e",1)])+glow(fx-90,hz,560,"#ffe3a4",0.8)+circle(fx-90,hz-10,54,"#fff0c8")+path(hills(w,hz-50,34,5),"#28605f",INK,3)+path(hills(w,hz-18,14,9),"#1c4648",INK,3)+wgrad(w,hz,h,[(0,"#3f9490",1),(0.3,"#1c5a62",1),(1,"#051820",1)])
    b+=put(fx-28,hz+87*s,N.man(dict(hip=(0,-52),lean=-4,head=-24,hand1=(25,-109),hd1=-62,hand2=(-24,-66),hd2=70,foot1=(9,0),foot2=(-9,0)),col="#8c6a4a"),s)+wgrad(w,hz,h,[(0,"#2f8583",0.42),(0.3,"#14525c",0.7),(0.6,"#061a22",1),(1,"#051820",1)])
    return b+"".join(f'<ellipse cx="{fx}" cy="{hz}" rx="{66+i*56}" ry="{8+i*8}" fill="none" stroke="#dff3ea" stroke-width="{f(4.4-i*0.6)}" opacity="{0.9-i*0.14:.2f}"/>' for i in range(6))+water(w,hz+6,(h-hz)*0.8,4,["#9fd6cc","#5fb0ab","#e9f6ea"],70)+g(bough(N,3,7,560,bend=30),f"translate({w+30} 90) rotate(6) scale(1.2)")+g(bough(N,8,4,360,bend=-20),f"translate({w+30} 20) rotate(-4) scale(1.2)")+gust(fx+80,hz-250,0.8,"#fff6df",0.6,5)
def s_prometheus(w,h,D):
    y0,ox,oy=(800,w-1080,60) if D else (1080,0,120); b=sky(w,h,[(0,"#0c0e24",1),(0.45,"#3c2450",1),(0.72,"#a34f4c",1),(1,"#f0b070",1)])+stars(w,h*0.4,130,5)+glow(w*0.42,y0-60,520,"#ffb77a",0.45)+peaks(w,y0-60,4,"#43345a","#e8dcdc",INK,8 if D else 5,(180,380))+path(hills(w,y0-10,26,3),"#2c2140",INK,3)+path(hills(w,y0+70,20,8),"#1a1429",INK,3)
    r=random.Random(4); P=sorted([(r.uniform(40,w*(0.62 if D else 0.95)),y0+r.uniform(14,(h-y0)*0.8)) for _ in range(20 if D else 26)],key=lambda p:p[1]); b+="".join(campfire(x,y,0.35+1.0*(y-y0)/(h-y0)) for x,y in P)
    C=[(1200,-160),(742,-160),(700,-40),(560,20),(520,150),(420,190),(372,300),(400,420),(362,540),(396,650),(300,720),(190,790),(210,900),(120,1100),(1200,1100)]; m=lambda x,y:(1080-x+(0 if D else 0)+0,y); K=lambda P:[(ox+x,oy+y) for x,y in P]
    if not D: C=C[:-3]+[(150,930),(260,1010),(420,1040),(560,1110),(760,1130),(900,1210),(1200,1240)]
    b+=crag(K(C),"#5d5068",5,INK,5,"#241b30","#b98a86",44); x,y,s=ox+330,oy+742,5.6; w1,w2=(x-24*s,y-106*s),(x+23*s,y-105*s); b+=""
    A1,A2=(ox+600,oy+110),(ox+470,oy+250); b+=chain([A1,w2],13,"#3b3a44","#0f0e16")+chain([(ox+430,oy+140),w1],13,"#3b3a44","#0f0e16")+"".join(circle(a,c,13,"#3b3a44",1,f'stroke="{INK}" stroke-width="5"') for a,c in(A1,(ox+430,oy+140)))+put(x,y,rim(titan(N),"#ffb277",1.0,-0.4),s,True)
    return b+"".join(circle(q[0],q[1]+8,17,"none",1,'stroke="#0f0e16" stroke-width="9"')+circle(q[0],q[1]+8,17,"none",1,'stroke="#8f8c98" stroke-width="4.6"') for q in(w1,w2))+eaglef(N,ox-40 if D else 130,oy+300 if D else 330,4.4 if D else 3.4,False)
def s_odysseus(w,h,D):
    hz,fx=(620,1360) if D else (900,560); b=sky(w,hz+4,[(0,"#050a1e",1),(0.6,"#14305a",1),(1,"#3d6a8a",1)])+stars(w,hz-60,240,8)+constel("bear",fx-330,130,1.7)+constel("pleiades",120 if D else 90,200 if D else 420,1.9)+moon(fx+(330 if D else 330),170 if D else 330,40)+path(f"M-60 {hz-60}C{w*0.1} {hz-90} {w*0.16} {hz-30} {w*0.3} {hz+4}H-60Z","#0f2547")
    b+=wgrad(w,hz,h,[(0,"#2c5f7c",1),(1,"#06132a",1)])+"".join(rect(fx+330-90-i*10+(i*37)%60,hz+8+i*13,120+i*14,3,"#f3ecd0",1,0.5-i*0.025) for i in range(16))+swell(w,hz+16,h-hz-60,("#2a5c7a","#0a1c38"),INK,5,6,17,170,"#8fb7c9")
    return b+g(raft(N),f"translate({fx} {hz+140}) scale(2.2) rotate(-4)")+put(fx-110,hz+112,N.man(dict(hip=(0,-30),lean=-4,head=-20,foot1=(26,0),foot2=(20,0),hand1=(24,-44),hand2=(-24,-40),grip="fist"),front=path("M-26 -44L-46 12",stroke=INK,w=3.4)+path("M-26 -44L-46 12",stroke=WOOD_L,w=2)),4.3)+swell(w,hz+176,h-hz-200,("#1d4a68","#08172f"),INK,9,4,20,200,"#8fb7c9")
def s_sisyphus(w,h,D):
    b=sky(w,h,[(0,"#0f0a15",1),(0.4,"#3c1728",1),(0.72,"#a83e2a",1),(1,"#e98a45",1)]); A=19 if D else 31; S=slope(-60,h*0.99,A) if D else slope(-60,1420,A); L=1330 if D else 640; c=S(L+250,-230); r=random.Random(3)
    b+=glow(c[0]+60,c[1]+30,620,"#ffb168",0.75)+"".join(poly([(x-q,-20),(x+q,-20),(x+q*0.1,l)],["#1c1120","#2c1a29"][i%2],1,f'stroke="{INK}" stroke-width="3"') for i,(x,q,l) in enumerate((70+i*w/12,r.uniform(36,80),r.uniform(80,250)) for i in range(13)))+path(hills(w,h*0.80 if D else 1240,40,6),"#5b1f2c",INK,3)
    P=[(-80,h+60),S(0),S(L*0.4,-6),S(L*0.75,5),S(L*1.15,-4),S(L*1.7),(w+80,h+60)]; b+=crag(P,"#33202b",4,INK,6,"#160d15","#7a4a48",50)+line("M"+"L".join(f"{f(a)} {f(q)}" for a,q in[S(30,16),S(L*0.5,12),S(L,20)]),5,"#c96a45",0.5)
    b+="".join(line(f"M{f(q[0])} {f(q[1])}v-58M{f(q[0])} {f(q[1]-20)}l-14 -20M{f(q[0])} {f(q[1]-24)}l13 -22",3.4,"#8fa08a")+"".join(circle(q[0]+a,q[1]+e,6,"#f1e6dc",1,f'stroke="{INK}" stroke-width="1.6"') for a,e in((0,-62),(-14,-42),(13,-48),(-6,-54),(7,-56))) for q in [S(L*t,40+30*(i%2)) for i,t in enumerate((0.12,0.2,0.31,0.44,0.62,0.7,1.05))])
    return b+on_slope(S(L),A,4.7,rim(stoneman(N),"#ffb168",0.9,-0.5))
def s_icarus(w,h,D):
    sx,sy=(w-170,150) if D else (w-190,230); hz=880 if D else 1360; u,d=rad([(0,"#fff8d8",1),(0.18,"#ffdf8a",1),(0.45,"#f2b15c",1),(0.75,"#7fb0ae",1),(1,"#2b6c86",1)],0.5,0.5,0.5); b=d+rect(0,0,w,h,"#2b6c86")+circle(sx,sy,w*0.95 if D else 1500,u)+rays_(sx,sy,130,1500,72,"#fffbe6",0.28,5)+circle(sx,sy,106,"#fffbe6",1,'stroke="#d98a3a" stroke-width="4"')
    b+=swell(w,hz,h-hz+60,("#4c93a0","#123c54"),INK,6,6,15,150,"#e6f4ea")+g(galley(N,sail="full",crew=5,sailc="#f0d9a8"),f"translate({w*0.2 if D else 240} {hz+50}) scale(0.3)")+put(w*0.40 if D else 170,330 if D else 520,flyer(N,col="#2f5d7a",hair="#d8d2c4"),1.9)
    x,y=(1290,740) if D else (520,1010); P=[(x+a,y+c) for a,c in((130,-430),(180,-350),(60,-500),(230,-440),(-130,-330),(-180,-200),(210,-160),(-90,-90),(40,-40),(-230,-90),(120,-560),(280,-280),(20,40),(-40,110))]; return b+"".join(circle(a+20,c+24,5,"#ffd36a",1,'stroke="#a8691f" stroke-width="2"') for a,c in P)+feathers(N,P)+put(x,y,rim(icarus(N),"#fff1bd",0.9,0.9),5.0)
def s_charon(w,h,D):
    hz,x,y=(520,1330,790) if D else (700,540,1010); s=5.0; b=sky(w,h,[(0,"#05090e",1),(0.32,"#10252a",1),(0.5,"#3a625c",1),(1,"#060d12",1)])+fogbank(w,hz-80,240,"#9dc0ae",0.45,3,26)+path(f"M-60 -60V{hz*0.42}C{w*0.2} {hz*0.2} {w*0.3} {hz*0.55} {w*0.5} {hz*0.36}S{w*0.85} {hz*0.24} {w+60} {hz*0.5}V-60Z","#0a1014",INK,4)+path(hills(w,hz-30,10,7),"#182628",INK,3)
    n=int(w/50); b+="".join(put(20+i*50+random.Random(i).uniform(-12,12),hz-16+random.Random(i+40).uniform(-8,14),soul(N,round(0.34+0.3*random.Random(i+9).random(),2),1,i%4==1,i),1.2+0.3*random.Random(i+3).random(),i%3==0) for i in range(n+1))+fogbank(w,hz-14,60,"#9dc0ae",0.4,8,24)+wgrad(w,hz,h,[(0,"#27504f",1),(1,"#03080c",1)])+water(w,hz+6,h-hz-40,5,["#6fa39a","#3e6f6c","#b9d6c9"],90)
    ship=put(x-24*s,y-6*s,charon(N),s*0.98)+put(x+10*s,y-4*s,soul(N,0.95,0.86,True,2),s*0.9)+put(x+31*s,y-4*s,soul(N,0.8,0.8,False,6),s*0.86)+put(x,y,boat(0,0,1,"#4a2f1e",INK,N.red,CREAM),s); cx,cy=x+10*s+28*0.86*s*0.9,y-4*s-68*0.86*s*0.9
    return b+glow(cx,cy,430,"#ffcf6e",0.6)+"".join(rect(cx-60-i*6+(i*31)%40,y+70+i*12,120+i*10,3,"#ffe3a0",1,0.5-i*0.04) for i in range(12))+ship+glow(cx,cy,90,"#ffe7a0",1)+obol(cx,cy,16)+rays_(cx,cy,26,58,12,"#fff2c4",0.9,3)+water(w,y+34,130,9,["#8fbcae","#2c5552","#d6e8d8"],40)
def s_penelope(w,h,D):
    F,fx=(850,1330) if D else (1180,470); b=sky(w,F,[(0,"#0a1230",1),(1,"#22345c",1)])+rect(0,70,w,22,"#4a3a5c")+meander(0,26,w,34,"#6f86b8",n=round(w/60),th=5)+rect(0,F,w,h-F,"#171d38")+"".join(line(f"M{x} {F}L{(x-w*0.6)*1.8+w*0.6} {h}",2.4,"#0c1126",0.8) for x in range(-200,w+300,130))+line(f"M0 {F}H{w}",4)
    wx,wy=(250,210) if D else (60,210); b+=window_(wx,wy,250,300,rect(wx,wy,250,300,"#0a1026")+g(stars(250,300,46,4),f"translate({wx} {wy})")+moon(wx+160,wy+90,34)+rect(wx,wy+230,250,70,"#1d4a68")+g(galley(N,crew=0),f"translate({wx+80} {wy+236}) scale(0.13)"))+glow(fx+390,F-420,560,"#ffb04a",0.75)
    b+=g(loom(N,0.52,True,w=330,h=470),f"translate({fx-110} {F+40}) scale(1.35)")+put(fx+190,F+66,rim(PEN(N,(31,-72),(29,-55),10,over="#7a2a3a",robe="#cfc8b8"),"#ffc67a",-1.0,-0.4),6.0,True)+lampstand(N,fx+400,F+70,440)+basket(N,fx-420 if D else fx-330,F+90,1.1)
    y=F+70; return b+path(f"M{fx-40} {F-160}C{fx-60} {F-20} {fx-120} {y} {fx-300} {y+40}S{w*0.35 if D else 260} {y-10} {w*0.24 if D else 120} {y+60}S{w*0.1 if D else 40} {y+20} -40 {y+70}",stroke="#c2394b",w=5)+path(f"M{fx-60} {F-160}C{fx-90} {F-10} {fx-170} {y+10} {fx-320} {y+60}S{w*0.33 if D else 300} {y+90} {w*0.2 if D else 160} {y+30}S{w*0.08 if D else 60} {y+100} -40 {y+40}",stroke=CREAM,w=5)
def s_orestes(w,h,D):
    F,fx=(780,1360) if D else (1130,560); b=sky(w,F,[(0,"#3f6d8c",1),(0.6,"#eab98a",1),(1,"#fbe3b4",1)])+glow(fx-200,F-160,640,"#fff0c4",0.8)+path(hills(w,F-90,40,5),"#9aa58c",INK,3)+path(hills(w,F-40,20,9),"#7d8c74",INK,3)
    r=[(fx+40,F+40),(fx+90,F-150),(fx+180,F-260),(fx+330,F-300),(fx+720,F-310),(fx+760,F+40)]; b+=crag(r,"#c9a679",6,INK,4.5,"#8a6448","#f0d6a6",24)+g(temple(N,8,c="#f4e8cd"),f"translate({fx+(400 if D else 330)} {F-310}) scale(1.15)")
    b+=path(f"M-20 {F+30}C{w*0.2} {F-10} {w*0.45} {F+16} {w*0.6} {F+4}S{w*0.9} {F-10} {w+20} {F+20}V{h+20}H-20Z","#dcc096",INK,4)+"".join(shp(f"M{fx-560-i*70} {F+90+i*76}Q{fx} {F+30+i*70} {fx+560+i*70} {F+90+i*76}V{F+126+i*76}Q{fx} {F+66+i*70} {fx-560-i*70} {F+126+i*76}Z",["#efe0bd","#e4d0a6","#d6bf92"][i],4) for i in range(3 if D else 4) for _ in[0] if i<3)
    b+=shp(f"M{fx-150} {F-30}H{fx+150}V{F-4}H{fx-150}Z","#efe3c6",5)+shp(f"M{fx-126} {F-4}H{fx-92}V{F+96}H{fx-126}ZM{fx+92} {F-4}H{fx+126}V{F+96}H{fx+92}Z","#cdb58a",5)+urn(N,fx-70,F-30,0.9,"#b5713a")+urn(N,fx+70,F-30,0.9,"#8d99a0"); ax=fx+230
    b+=put(ax,F+104,athena(N,(25,-85),(-19,-60),head=6,hd1=14),5.4,True)+staff_px(N,ax+19*5.4,F+104,F+104-118*5.4)+put(fx-290,F+104,SUP(N),4.9)+pebble(fx+92,F+104-77*5.4+20,14,CREAM); return b
def s_horse(w,h,D):
    F,fx,k=(860,1120,1.5) if D else (1200,170,1.5); b=sky(w,F,[(0,"#2c3f6b",1),(0.5,"#d0745f",1),(1,"#ffd894",1)])+glow(w*0.3,F-190,620,"#fff0c0",0.85)+circle(w*0.3,F-200,64,"#fff6d8")+rect(0,F-200,w,120,"#3f7f8e")+water(w,F-190,90,4,["#ffe3b0","#1d5262"],60)
    b+="".join(g(galley(N,crew=0,sailc=c),f"translate({x} {F-150+q}) scale({z})") for x,q,z,c in((w*0.10,0,0.24,CREAM),(w*0.22,-22,0.15,"#f0d9a8"),(w*0.40,10,0.28,CREAM),(w*0.52,-26,0.13,"#f0d9a8")))+path(hills(w,F-86,12,5),"#e2c08a",INK,4)+rect(0,F-50,w,h-F+60,"#e2c08a")+"".join(line(f"M{f(x)} {f(y)}q30 -8 70 0",2.6,INK,0.35) for x,y in [(random.Random(i).uniform(0,w),random.Random(i+50).uniform(F-20,h-30)) for i in range(40)])
    if D: b+=wall(N,w-190,F-10,260,520,4,"#b08a68")+wall(N,w-90,F-10,200,680,6,"#a07a5a")
    b+=f'<ellipse cx="{fx+270*k}" cy="{F+20}" rx="{300*k}" ry="26" fill="#7a5a36" opacity="0.5"/>'+g(horse(N)+garland(312,150,412,162,44,9,1.0),f"translate({fx} {F+20-540*k}) scale({k})")
    return b+put(fx-90,F+70,N.rob({**CALM,"head":-16,"hand1":(28,-86),"hd1":-30},over="#2f5d7a",beard=True),2.7)+put(fx-10,F+76,N.rob({**CALM,"head":-14,"hand1":(20,-70)},female=True,over="#c9a24a"),2.6)+put(fx+(560 if D else 620)*1.0+40,F+80,N.man({**CALM,"head":-16,"hand1":(26,-88),"hd1":-40}),2.8,True)
def s_ship(w,h,D):
    F,fx,k=(700,1310,1.32) if D else (1080,540,1.30); b=sky(w,F-60,[(0,"#5b93a8",1),(1,"#f3e3bd",1)])+glow(w*0.25,F-160,520,"#fff3cc",0.8)+crag([(w*0.02,F-60),(w*0.05,F-150),(w*0.11,F-210),(w*0.25,F-222),(w*0.31,F-170),(w*0.36,F-60)],"#c9b48a",3,INK,3.4,"#a08a66","#efe0b8",12)+g(temple(N,8,c="#f8f1df"),f"translate({w*0.18} {F-222}) scale(0.62)")+rect(0,F-66,w,90,"#4c93a0")+water(w,F-60,80,4,["#cfe8e2","#2f6f78"],50)+rect(0,F+20,w,h,"#e0c79a")+line(f"M0 {F+20}H{w}",4)
    b+="".join(line(f"M{f(x)} {f(y)}l60 5",2.6,INK,0.35) for x,y in [(random.Random(i).uniform(0,w),random.Random(i+50).uniform(F+60,h-30)) for i in range(34)])+f'<ellipse cx="{fx}" cy="{F+190}" rx="{330*k}" ry="22" fill="#8a6b43" opacity="0.5"/>'+g(galley(N,0.55,"furled",False,0,keel=True,old="#5b4a42",new="#e0aa62"),f"translate({fx} {F+54}) scale({k})")
    return b+put(fx-(420 if D else 380),F+254,WRIGHT(N),3.7)+plankpile(N,fx+130,F+270,1.05)+plankpile(N,fx-130,F+268,0.9,False,3)+put(fx+400,F+240,talker(N,True,True,over="#2f5d7a"),3.6,True)
def s_oedipus(w,h,D):
    F,fx=(620,1350) if D else (900,470); b=sky(w,F,[(0,"#3a2747",1),(0.45,"#b9553f",1),(1,"#f8cf86",1)])+glow(fx+120,F-110,620,"#ffe0a0",0.85)+circle(fx+120,F-120,78,"#fff0c4")+path(hills(w,F-60,30,8),"#8f5344",INK,3); c="#9a6c50"; q=fx-(-60 if D else -20)
    b+=wall(N,q-30,F,470,120,2,c,24)+"".join(wall(N,q+x,F,70,l,i+3,"#a87a5a",20) for i,(x,l) in enumerate(((-60,190),(110,170),(270,170),(410,200))))+gate(N,q+225,F,86,130,0,"#b98a66","#3a2018")+path(f"M-20 {F-4}H{w+20}V{h+20}H-20Z","#b87c52",INK,4)
    y=F+300; b+=path(f"M{q+196} {F}H{q+256}C{q+290} {F+70} {fx+330} {F+130} {w+40} {F+190}V{h+40}H{w*0.30 if D else -40}C{w*0.5 if D else 200} {F+330} {q+120} {F+120} {q+196} {F}Z","#dcab74",INK,3.4)+"".join(line(f"M{f(a)} {f(e)}l60 6",2.6,INK,0.35) for a,e in [(random.Random(i).uniform(0,w),random.Random(i+50).uniform(F+50,h-30)) for i in range(34)])+"".join(line(f"M{a} {e}q-6 -30 -20 -40M{a} {e}q2 -34 12 -46M{a} {e}q10 -20 26 -26",3.4,"#5b3a26") for a,e in((w*0.08,F+120),(w*0.22,F+260),(w*0.45,F+90)))
    b+="".join(poly([(a-18,y),(a+26,y),(a-190,y+130),(a-330,y+130)],"#4a2430",0.35) for a in(fx-130,fx+20))+"".join(bird(a,e,z,INK,4) for a,e,z in((w*0.3,170,1.4),(w*0.36,220,1.1),(w*0.42,150,1.2),(w*0.25,250,0.9)))
    return b+put(fx-190,y,rim(GUIDE(N),"#ffe0a0",-0.9,-0.5),4.4,True)+put(fx,y+4,rim(beggar(N),"#ffe0a0",-0.9,-0.5),4.8,True)
def s_orpheus(w,h,D):
    hx,hy=(1480,300) if D else (720,430); b=rect(0,0,w,h,"#fff3c9")+glow(hx,hy,360,"#ffffff",1)+path(hills(w,hy+60,20,4),"#8fb0a0")+cave(w,h,(hx,hy,132,176),("#5f5a86","#0c0a1c"),5,8); y=880 if D else 1220
    b+=path(f"M{hx-120} {hy+166}C{hx-200} {hy+300} {hx-600} {y-60} -60 {y+20}V{h+40}H{w+60}V{y}C{w-60} {y-120} {hx+160} {hy+320} {hx+84} {hy+158}Z","#2a2650",INK,4)+"".join(line(f"M{f(a)} {f(e)}l80 7",2.8,"#8f88c0",0.4) for a,e in [(random.Random(i).uniform(0,w),random.Random(i+50).uniform(y-20,h-30)) for i in range(26)])+poly([(hx-110,hy-140),(hx+110,hy-140),(hx+230,h),(hx-520,h)],"#fff0c0",0.09)+glow(hx,hy,520,"#fff0c0",0.5)
    e=EURY(N,robe="#dfe6ee",over="#9fb0cc",skin="#dfe3ea",hair="#5a5f7a"); x=hx-(560 if D else 460); s=5.4
    return b+glow(x,y-300,340,"#a9b8e8",0.45)+smoke(x-40,y+20,2.0,"#c9d3f2",0.42,5,16)+put(x,y,fade(e,26,-80,-16,-6,((0,1),(0.45,0.92),(1,0.02))),s)+smoke(x+10,y+40,1.7,"#e6ecff",0.45,9,14)+put(x+330,y-26,rim(ORPH(N),"#fff0c0",1.0,-0.5),5.5)
SCENES=[("tantalus","Tantalus alone in still water at sunset",s_tantalus),("prometheus","The Titan on his cliff, and people's fires in the valley",s_prometheus),("odysseus","The raft under the Bear and the Pleiades",s_odysseus),("sisyphus","One long slope in the underworld",s_sisyphus),("icarus","The fall, seen from the height",s_icarus),("charon","The ferry leaves the crowd on the bank",s_charon),("penelope","Lamplight, the loom and a loose thread",s_penelope),("orestes","The court on the Areopagus before the first case",s_orestes),("trojan-horse","The horse on an empty beach at dawn",s_horse),("ship-of-theseus","The ship in the dock, half old and half new",s_ship),("oedipus","The road away from Thebes",s_oedipus),("orpheus","The mouth of the cave, one step too soon",s_orpheus)]
# =============== ELEMENTS, transparent 1000 x 1000 ===============
def walk2(T=N): return put(690,950,GUIDE(T),7.4)+put(370,952,beggar(T),8.0)
def cuff(x,y,r=30): return circle(x,y,r,"none",1,f'stroke="{INK}" stroke-width="22"')+circle(x,y,r,"none",1,'stroke="#8f8c98" stroke-width="12"')
def e_bound(): s=7.0; x,y=500,960; a,b=(x+24*s,y-106*s),(x-23*s,y-105*s); return chain([(900,40),a],20,"#55525f",INK)+chain([(90,60),b],20,"#55525f",INK)+put(x,y,titan(N),s)+cuff(a[0],a[1]+8,24)+cuff(b[0],b[1]+8,24)
def e_tantalus(): s=13.5; y=640; return clip(f"M0 0H1000V{y}H0Z",put(380,y+87.2*s,N.man(dict(hip=(0,-52),lean=-4,head=-24,hand1=(25,-109),hd1=-62,hand2=(-24,-66),hd2=70,foot1=(9,0),foot2=(-9,0)),col="#8c6a4a"),s))+"".join(f'<ellipse cx="460" cy="{y+i*6}" rx="{190+i*82}" ry="{26+i*22}" fill="none" stroke="{["#2f8583","#5fb0ab","#8fccc4","#bfe3da"][i]}" stroke-width="{12-i*2}"/>' for i in range(4))
def e_ship(k): return g(galley(N,k,"furled",False,0,keel=True,old="#5b4a42",new="#e0aa62"),"translate(495 800) scale(1.42)")
def helmet_big(): S=skeleton(CALM); H=head_paths(S,False,False); c=H["c"]; return g(thin(helm(H,N),0.42),f"translate(560 560) scale(27) translate({f2(-c[0])} {f2(-c[1])})")
def e_eury(): return smoke(480,960,3.0,"#a9b8e0",0.5,5,16)+put(400,950,fade(EURY(N,robe="#dfe6ee",over="#9fb0cc",skin="#dfe3ea",hair="#5a5f7a"),26,-80,-16,-6,((0,1),(0.45,0.94),(1,0.06))),8.4)
ELEMENTS=[("tantalus","fruit-bough","Bough heavy with pomegranate, pear, apple, fig and olive",lambda: g(bough(N,3,6,560,bend=70),"translate(950 380) scale(1.26)")),
 ("tantalus","pomegranate","Pomegranate with two leaves",lambda: g(leaf(4,-8,-30,60,17,N.leaf,INK,1.6)+leaf(-4,-8,210,60,17,"#7d9a5e",INK,1.6)+thin(fruit("pom",0,0,1.0,N),0.75),"translate(500 330) scale(7.8)")),
 ("tantalus","tantalus-in-the-lake","Tantalus up to his chin, one arm out of the water",e_tantalus),("tantalus","empty-cup","Eye cup with nothing in it",lambda: kylix(N,500,470,2.15)),
 ("prometheus","fire-in-a-fennel-stalk","The stolen fire in a fennel stalk",lambda: fennel(N,500,950,3.9)),("prometheus","eagle","The eagle, wings up",lambda: eaglef(N,480,790,12)),("prometheus","prometheus-bound","The Titan with both wrists chained",e_bound),
 ("prometheus","broken-chain","Chain with an open cuff",lambda: chain([(70,250),(250,420),(430,440)],46,"#6b6875",INK)+chain([(610,600),(770,640),(930,800)],46,"#6b6875",INK)+path("M470 520A92 92 0 1 1 560 610",stroke=INK,w=56)+path("M470 520A92 92 0 1 1 560 610",stroke="#8f8c98",w=36)+line("M400 560l-50 60M450 620l-20 70M540 660l10 60",12,BRASS)),
 ("odysseus","bound-to-the-mast","The ship with Odysseus tied to the mast",lambda: g(galley(N,stripe=N.red,bound=N.man(dict(hip=(0,-52),lean=5,head=-20,a1=(-20,10),a2=(-26,6),foot1=(4,0),foot2=(-3,0)),col="#e9dcbd"),crew=7),"translate(495 780) scale(1.42)")),
 ("odysseus","siren","Siren as the Greeks drew her: a bird with a woman's head",lambda: put(640,950,siren(N),7.2)),("odysseus","raft","The raft from Calypso's island",lambda: g(raft(N),"translate(500 820) scale(3.5)")+put(330,775,N.man(dict(hip=(0,-30),lean=-4,head=-20,foot1=(26,0),foot2=(20,0),hand1=(24,-44),hand2=(-24,-40),grip="fist"),front=path("M-26 -44L-46 12",stroke=INK,w=3.4)+path("M-26 -44L-46 12",stroke=WOOD_L,w=2)),6.6)),
 ("odysseus","cyclops","Polyphemus with his cup of wine",lambda: put(430,950,giant(N,dict(hip=(0,-30),lean=-4,head=-6,foot1=(28,0),foot2=(20,0),hand1=(26,-52),hand2=(16,-44),grip="fist")),11)+put(430+27*11,950-55*11,path("M0 0V8M-5 9H5",stroke=INK,w=0.9)+path("M-9 -8C-7 3 7 3 9 -8Z",N.white,INK,0.7),11)),
 ("sisyphus","man-and-stone","Sisyphus and the stone on a wedge of hill",lambda: (lambda S: crag([(20,930),S(0),S(500,-4),S(1000),(975,930)],"#5b4450",4,INK,6,"#2c1c28","#9a7468",14)+on_slope(S(190),18,5.0,stoneman(N)))(slope(30,900,18))),("sisyphus","stone","The stone",lambda: boulder(500,500,430,3,"granite",ROLL,edge=INK,ew=10)),
 ("icarus","icarus-falling","Icarus head down between his wings",lambda: put(370,880,icarus(N),7.6)),("icarus","wings","A pair of wings in feather, thread and wax",lambda: put(500,800,daedal_wing(N,(4,0),1,1,-6)+daedal_wing(N,(-4,0),1,-1,6),8.2)+rect(470,740,60,150,"#7a4a2a",14,1,f'stroke="{INK}" stroke-width="8"')+line("M474 780H526M474 820H526M474 860H526",7,BRASS_L)),("icarus","feather","One feather with a drop of wax",lambda: g(thin(feather(0,0,0,1,N),0.4),"translate(130 720) rotate(-38) scale(8.6)")+path("M690 640C650 710 640 740 640 770A50 50 0 0 0 740 770C740 740 730 710 690 640Z","#ffd36a",INK,9)),("icarus","sun","Sun with straight rays",lambda: "".join(poly([(500+250*math.cos(a-0.07),500+250*math.sin(a-0.07)),(500+(460 if i%2 else 390)*math.cos(a),500+(460 if i%2 else 390)*math.sin(a)),(500+250*math.cos(a+0.07),500+250*math.sin(a+0.07))],"#d98a3a",1,f'stroke="{INK}" stroke-width="7" stroke-linejoin="round"') for i,a in enumerate([TAU*i/24 for i in range(24)]))+circle(500,500,225,"#ffd36a",1,f'stroke="{INK}" stroke-width="9"')+circle(500,500,180,"none",1,'stroke="#d98a3a" stroke-width="7"')),
 ("charon","ferry","Charon, two passengers and one coin",lambda: put(330,740,charon(N),7.0).replace("scale(7 7)","scale(6.6 6.6)")+put(570,752,soul(N,1,0.86,True,2,"#a9bdc4"),6.4)+put(715,752,soul(N,1,0.8,False,6,"#a9bdc4"),6.2)+put(500,780,boat(0,0,1,"#4a2f1e",INK,N.red,CREAM),7.2)+obol(570+28*0.86*6.4,752-68*0.86*6.4,24)),("charon","obol","Small silver coin with an owl",lambda: obol(500,500,440,"#d9dadb")),("charon","soul","A shade holding out one hand",lambda: put(460,960,soul(N,1,1,True,2,"#a9bdc4"),9.4)),
 ("penelope","loom","Upright loom with the cloth half undone",lambda: g(loom(N,0.62,True,w=330,h=470),"translate(500 940) scale(1.82)")),("penelope","penelope","Penelope at work",lambda: put(400,950,PEN(N,(31,-84),(30,-70),-4),8.8)),("penelope","yarn-basket","Basket of yarn",lambda: g(thin(basket(N,0,0,1),0.55),"translate(500 850) scale(8.2)")),("penelope","spindle","Drop spindle with red thread",lambda: g(spindle(N),"translate(480 760) scale(1.72)")),
 ("orestes","athena","Athena with helmet, aegis and spear",lambda: put(520,960,athena(N,(26,-74),(-20,-60)),8.0)+staff_px(N,520+25*8,960,140,12)),("orestes","fury","A Fury with snakes and torch",lambda: put(500,950,fury(N),7.6)),("orestes","orestes-suppliant","Orestes with the suppliant's branch",lambda: put(420,950,SUP(N),8.2)),("orestes","voting-urns","Two urns, six dark pebbles, six light, and one more",lambda: urn(N,280,700,2.5,"#b5713a")+urn(N,720,700,2.5,"#8d99a0")+"".join(pebble(q+(i%3)*70-70,790+(i//3)*64,29,c) for q,c in((280,"#3a3f4a"),(720,CREAM)) for i in range(6))+pebble(720,215,34,CREAM)+line("M720 150v-56M690 160v-40M750 160v-40",8,INK,0.6)),
 ("trojan-horse","wooden-horse","The horse on its wheels",lambda: g(horse(N),"translate(52 34) scale(1.72)")),("trojan-horse","horse-cut-open","The horse with the soldiers inside",lambda: g(horse(N,cut=True),"translate(52 34) scale(1.72)")),("trojan-horse","open-gate","City gate standing open at night",lambda: wall(N,60,940,240,660,2,merlon=44)+wall(N,700,940,240,660,5,merlon=44)+gate(N,500,940,300,560,0.9,inner="#1e2c4a")),("trojan-horse","helmet","Crested helmet",helmet_big),
 ("ship-of-theseus","ship-as-it-came-home","The ship with every old plank",lambda: e_ship(0)),("ship-of-theseus","ship-half-replaced","The ship with half its planks replaced",lambda: e_ship(0.5)),("ship-of-theseus","ship-all-new","The ship with no old plank left",lambda: e_ship(1)),("ship-of-theseus","old-planks","A pile of old planks",lambda: g(thin(plankpile(N,0,0,1),0.7),"translate(500 640) scale(3.5)")),("ship-of-theseus","shipwright","Shipwright with mallet and chisel",lambda: put(420,960,WRIGHT(N),6.9)),
 ("oedipus","oedipus-and-antigone","Blind Oedipus led by Antigone",walk2),("oedipus","fallen-crown","A crown on its side",lambda: g(thin(crown_(N,0,0,1),0.55),"translate(560 700) rotate(-22) scale(8.0)")),("oedipus","closed-gate","City gate, shut",lambda: wall(N,60,940,240,660,2,"#b98a66",44)+wall(N,700,940,240,660,5,"#b98a66",44)+gate(N,500,940,300,560,0,"#c99a72","#4a2a1c")),
 ("orpheus","lyre","Lyre",lambda: g(lyre(0,0,1,0,BRASS,INK,CREAM),"translate(500 640) scale(23)")),("orpheus","orpheus-turning","Orpheus as he turns",lambda: put(520,950,ORPH(N),8.2)),("orpheus","eurydice-fading","Eurydice becoming smoke",e_eury)]
# =============== POSTERS ===============
THEMES=["The thing just out of reach","The gift that costs the giver","The long way home","The work that is never done","The limit you were told about","The crossing and its price","The art of delay","When a court replaces revenge","The gift to look inside","What stays when every part is changed","The truth you went looking for","The last look"]
FOCUS=[480,520,420,470,500,580,540,560,560,520,700,520]
def tondo(i,x,y,R,ring=GLOSS): k=R/436; return circle(x,y,R+16*R/200,ring)+circle(x,y,R+9*R/200,"none",1,f'stroke="{CLAYC}" stroke-width="{f(3*R/200)}"')+clip(ell(x,y,R,R),g(PLATES[i][4](),f"translate({f(x-min(max(FOCUS[i],436),644)*k)} {f(y-436*k)}) scale({k:.4f})"))+circle(x,y,R,"none",1,f'stroke="{INK}" stroke-width="{f(5*R/200)}"')
def q_twelve():
    w,h=1600,2500; b=paperbg(w,h,5)+frame2(w,h)+ptitle("Twelve Greek stories","that people still use to think with",w,180,122)
    for i,P in enumerate(PLATES): x,y=310+(i%3)*490,530+(i//3)*520; b+=tondo(i,x,y,180)+text(P[1],"fell",52,x,y+252,INK,maxw=440)+text(THEMES[i],"felli",31,x,y+290,P[5],maxw=440)
    return b
def q_ship():
    w,h=1600,2400; b=paperbg(w,h,9)+frame2(w,h)+ptitle("Is it the same ship?","one plank at a time",w,180,124); L=[(0,"The day it came home","Every plank is old."),(0.25,"Some years later","A quarter of the planks are new."),(0.5,"Later still","Half and half."),(0.75,"Long after","Most of it is new."),(1,"One day","No old plank is left.")]
    for i,(k,t,n) in enumerate(L):
        y=500+i*285; b+=g(galley(N,k,"none",False,0,mast=False,keel=True,old="#5b4a42",new="#e0aa62"),f"translate(480 {y}) scale(0.92)")+text(t,"fell",62,880,y-44,INK,0,"start",620)+text(n,"fellr",40,880,y+14,MU,0,"start",620)+(line(f"M80 {y+110}H1520",2.4,INK,0.3) if i<4 else "")
    y=1950; b+=rect(56,y-104,w-112,428,"#2f6f78")+g(galley(N,0,"none",False,0,mast=False,keel=True,old="#5b4a42"),f"translate(430 {y+160}) scale(0.92)")+text("And if somebody saved the old planks","fell",56,1130,y+20,CREAM,maxw=760)+text("and built a second ship from them?","fell",56,1130,y+88,CREAM,maxw=760)+text("Plutarch reports the first question.","fellr",36,1130,y+176,"#f0d694",maxw=760)+text("Thomas Hobbes added the second in 1655.","fellr",36,1130,y+226,"#f0d694",maxw=760)
    return b+text("What makes a thing itself: its parts, its shape, or its history?","felli",44,w/2,h-62,INK,maxw=1400)
def q_vote():
    w,h=1600,2200; b=rect(0,0,w,h,"#23344d")+glow(800,900,900,"#3f5f86",0.8)+"".join(rect(q,300,56,1130,"#2e4564",0,0.9) for q in(120,250,1294,1424))+ptitle("When the votes are equal","Orestes before the court of Athens",w,190,124,CREAM)
    b+=put(800,1420,athena(N,(30,-92),(-24,-58),head=4,hd1=20),9.4)+staff_px(N,800-26*9.4,1420,520,13); hx,hy=800+33*9.4,1420-90*9.4; b+=pebble(hx+2,hy+50,24,CREAM)+line(f"M{hx+2} {hy+2}v-34M{hx-16} {hy+8}v-24M{hx+20} {hy+8}v-24",5,CREAM,0.5)
    b+=rect(0,1420,w,h-1420,"#c9a679")+line(f"M0 1420H{w}",6)+urn(N,330,1600,1.75,"#b5713a")+urn(N,1270,1600,1.75,"#8d99a0")+"".join(pebble(q+(i%3)*78-78,1660+(i//3)*62,31,c) for q,c in((330,"#2a2f3a"),(1270,CREAM)) for i in range(6))+text("guilty","fell",64,330,1830,INK)+text("not guilty","fell",64,1270,1830,INK)
    t,n=wraptext("In the play the count comes out even, and Athena has said beforehand what that means: the man goes free.","fellr",46,800,1960,INK,1240,1.2,"mid"); return b+t+text("Aeschylus, The Eumenides, 458 BC","felli",38,800,h-76,"#6a3a22")+frame2(w,h,INK)
def q_between():
    w,h=1600,2400; u,d=lin([(0,"#fff6cf",1),(0.16,"#ffd98a",1),(0.36,"#efb27a",1),(0.55,"#a9c8c4",1),(0.72,"#4c93a0",1),(1,"#0e2c46",1)]); b=d+rect(0,0,w,h,u)+rays_(800,-60,320,1500,64,"#fffbe6",0.32,6)+circle(800,-60,300,"#fffbe6",1,'stroke="#d98a3a" stroke-width="7"')+swell(w,1740,210,("#3a8494","#1f6076"),INK,4,4,17,170,"#e6f4ea")+wgrad(w,1956,h,[(0,"#1f6076",1),(1,"#0a2238",1)])
    b+="".join(line(f"M{x} {1000+36*math.sin(x/180)}l34 {10*math.cos(x/180)}",6,INK,0.55) for x in range(70,1540,68))+put(330,1190,flyer(N,col="#2f5d7a",hair="#d8d2c4"),3.8)+put(1090,1270,flyer(N,False),4.6)+feathers(N,[(1250,640),(1330,560),(1180,560),(1290,760)],3)+"".join(circle(x,y,8,"#ffd36a",1,'stroke="#a8691f" stroke-width="3"') for x,y in((1230,700),(1300,650),(1200,620)))
    return b+text("Too high, and the sun melts the wax.","fell",74,800,420,INK,maxw=1400)+text("Fly between the two.","fell",130,800,1560,INK,maxw=1400)+text("inter utrumque vola","felli",60,800,1640,"#7a3a1c")+text("Too low, and the sea soaks the feathers.","fell",74,800,2060,CREAM,maxw=1400)+text("Daedalus to his son. Ovid, Metamorphoses, book 8","fellr",40,800,h-90,"#f0d694")+frame2(w,h,INK)
def wheel_(c,n=7): return "".join(path(f"M{f(60*math.cos(a)*0.2)} {f(60*math.sin(a)*0.2)}Q{f(50*math.cos(a+0.7))} {f(50*math.sin(a+0.7))} {f(72*math.cos(a+1.3))} {f(72*math.sin(a+1.3))}",stroke=c,w=7) for a in [TAU*i/n for i in range(n)])
def ic(b,x=0,y=0,s=1.0): return g(b,f"translate({x} {y}) scale({s})")
def flower_(): return "".join(leaf(0,14,a,62,17,"#e9b7c0" if i%2 else "#f6dde0",INK,3) for i,a in enumerate((-160,-20,-130,-50,-90)))+line("M0 14V60",7,"#5e7d4c")
def ox_(): return thin(path("M0 0C-6 -22 -2 -36 14 -38H66C74 -50 92 -52 100 -42L106 -30L96 -24L84 -26L78 0H70L68 -16H20L14 0Z","#f1e4cb",INK,2.6)+line("M94 -48q6 -10 14 -8M84 -46q-2 -12 6 -16",3)+circle(94,-38,2,INK),1)
STOPS=[("Troy","the start",lambda: ic(horse(N,wheels=False),-62,-62,0.24)),("The Cicones","a raid goes wrong",lambda: ic(helm(head_paths(skeleton(CALM),False,False),N),-10,560,6)),("The Lotus-eaters","they forget home",flower_),("The Cyclops","\u201cMy name is Nobody\u201d",lambda: path(sm([(-66,0),(0,-44),(66,0),(0,40)]),CREAM,INK,6)+circle(0,-2,28,"#8a6a3c",1,f'stroke="{INK}" stroke-width="5"')+circle(0,-2,12,INK)),
 ("Aeolus","one month, a bag of winds",lambda: ic(gust(0,0,1,CREAM,1,8),-76,-34,0.7)),("The Laestrygonians","eleven ships lost",lambda: ic(crag([(-50,60),(-56,-30),(-20,-64),(10,-30),(44,-52),(60,60)],"#7b6a78",3,INK,5,None,None,8))),("Circe","one year",lambda: kylix(N,0,-6,0.36)),("The land of the dead","he asks the way",lambda: put(0,64,soul(N,1,1,False,2),1.4)),
 ("The Sirens","wax and rope",lambda: put(14,66,siren(N),1.36)),("Scylla and Charybdis","six men taken",lambda: wheel_(CREAM)+circle(0,0,10,INK)),("Cattle of the Sun","the last ship is lost",lambda: ic(ox_(),-68,30,1.3)),("Calypso","seven years",lambda: ic(raft(N),0,50,0.5)),("The Phaeacians","he tells the story",lambda: ic(lyre(0,0,1,0,BRASS,INK,CREAM),0,24,3.4)),("Ithaca","home",lambda: ic(loom(N,0.6),0,68,0.31))]
def q_odyssey():
    w,h=1600,2400; b=rect(0,0,w,h,"#1f5570")+"".join(line(f"M{f(x)} {f(y)}q14 -16 28 0t28 0",4,"#5f9aae",0.5) for x,y in [(random.Random(i).uniform(60,1500),random.Random(i+500).uniform(320,2300)) for i in range(150)])+ptitle("Ten years, fourteen stops","the Odyssey in the order it happened",w,180,118,CREAM)
    X=[300,800,1300]; P=[]; k=0
    for row in range(5):
        for c in (range(3) if row%2==0 else range(2,-1,-1)):
            if k<14: P.append((X[c]+(0 if k<12 else 0),500+row*385)); k+=1
    d_=f"M{P[0][0]} {P[0][1]}"
    for a,c in zip(P,P[1:]): d_+=f"L{c[0]} {c[1]}" if a[1]==c[1] else f"C{a[0]+(250 if a[0]>800 else -250)} {a[1]} {c[0]+(250 if a[0]>800 else -250)} {c[1]} {c[0]} {c[1]}"
    b+=path(d_,"none",INK,20)+path(d_,"none","#f0d694",9)
    for i,((x,y),(n,t,fn)) in enumerate(zip(P,STOPS)): b+=circle(x,y,112,["#d9824a","#2f6f78","#7a2a3a","#8d7a4a"][i%4],1,f'stroke="{INK}" stroke-width="7"')+circle(x,y,101,"none",1,f'stroke="{PAPER}" stroke-width="2.4" stroke-opacity="0.8"')+clip(ell(x,y,100,100),g(fn(),f"translate({x} {y})"))+circle(x-88,y-80,30,PAPER,1,f'stroke="{INK}" stroke-width="5"')+text(str(i+1),"fell",38,x-88,y-67,INK)+shp(rr(x-226,y+118,452,106,10),PAPER,5)+text(n,"fell",46,x,y+164,INK,maxw=420)+text(t,"fellr",32,x,y+205,MU,maxw=420)
    t,n=wraptext("Homer starts the poem near the end, with Calypso. Odysseus tells most of the rest himself, at a dinner.","fellr",40,1300,1995,CREAM,420,1.22,"mid"); return b+t+frame2(w,h,"#f0d694")
def q_again():
    w,h=1600,2200; b=paperbg(w,h,11)+frame2(w,h)+ptitle("Three who begin again","for three different reasons",w,180,124); L=[(0,"Tantalus","begins again because he wants.","The water leaves each time he bends."),(3,"Sisyphus","begins again because he must.","The stone leaves each time he nears the top."),(6,"Penelope","begins again because she chooses to.","For three years it keeps the suitors waiting.")]
    for i,(k,n,t,u_) in enumerate(L):
        y=600+i*570; q=1 if i%2==0 else -1; x=430 if q>0 else 1170; b+=tondo(k,x,y,232)+"".join(path(f"M{f(x+282*math.cos(a))} {f(y+282*math.sin(a))}A282 282 0 0 1 {f(x+282*math.cos(a+1.6))} {f(y+282*math.sin(a+1.6))}",stroke=PLATES[k][5],w=9)+g(path("M-16 -18L18 0L-16 18Z",PLATES[k][5]),f"translate({f(x+282*math.cos(a+1.62))} {f(y+282*math.sin(a+1.62))}) rotate({f(math.degrees(a+1.62)+90)})") for a in(-2.3,0.84)); xx=780 if q>0 else 820; an="start" if q>0 else "end"
        b+=text(n,"fell",104,xx,y-50,INK,0,an)+text(t,"felli",48,xx,y+24,PLATES[k][5],0,an,700)+text(u_,"fellr",36,xx,y+84,MU,0,an,700)
    return b+text("The same movement can be hunger, punishment or strategy.","felli",44,w/2,h-76,INK,maxw=1400)
POSTERS=[("twelve-stories","All twelve stories in round pictures, each with its theme",q_twelve,(1600,2500)),("is-it-the-same-ship","The ship of Theseus in five stages, and the second question",q_ship,(1600,2400)),("when-the-votes-are-equal","Two urns, equal pebbles and Athena's rule",q_vote,(1600,2200)),("fly-between-the-two","Daedalus's advice to his son, from Ovid",q_between,(1600,2400)),("the-odyssey-in-order","Fourteen stops in the order they happened",q_odyssey,(1600,2400)),("three-who-begin-again","Tantalus, Sisyphus and Penelope compared",q_again,(1600,2200))]
# =============== PATTERNS, seamless 800 x 800 ===============
def t_feathers(): r=random.Random(6); return rect(0,0,800,800,"#2b6c86")+toss([(80+(i%5)*160+(80 if (i//5)%2 else 0),80+(i//5)*160,90,g(feather(-48,0,0,1.15,N,["#f0e6cf","#f0d9a8","#e9dcbd"][i%3])+circle(70,34,6,"#ffd36a",1,'stroke="#a8691f" stroke-width="2.4"'),f"rotate({r.randrange(360)})")) for i in range(25)])
def t_fruit(): return rect(0,0,800,800,"#143f46")+toss([(100+(i%4)*200+(100 if (i//4)%2 else 0),100+(i//4)*200,110,g(leaf(6,-34,-24,58,16,"#5e7d4c",INK,2)+leaf(-6,-34,204,58,16,"#7d9a5e",INK,2)+fruit(["pom","pear","fig","apple"][(i+i//4)%4],0,-28,1.25,N),f"rotate({[-14,10,-6,18][i%4]}) scale(1.35)")) for i in range(16)])
def t_coins(): return rect(0,0,800,800,"#17252b")+toss([(80+(i%5)*160+(80 if (i//5)%2 else 0),80+(i//5)*160,60,obol(0,0,46,["#d9dadb",BRASS_L][i%2]) if (i+i//5)%2==0 else g(boat(0,8,1,"#6b4a2c",INK,N.red,CREAM),"scale(1.05)")) for i in range(25)])
def t_bands():
    b=rect(0,0,800,800,CLAYC); K=GLOSS
    for y0 in(0,400): b+=rect(0,y0,800,8,K)+meander(-100,y0+18,1000,44,K,n=20,th=6)+rect(0,y0+74,800,8,K)
    b+="".join(g(galley(BF,crew=5,sailc=BF.white),f"translate({x} 300) scale(0.46)") for x in(0,400,800))+waves(-80,900,336,50,K,1); b+="".join(g(horse(BF),f"translate({x} 506) scale(0.46)") for x in(-160,107-0,373,640))
    return b
PATTERNS=[("feathers-and-wax","Feathers and drops of wax on sea blue",t_feathers),("fruit-out-of-reach","Pomegranate, pear, fig and apple on dark teal",t_fruit),("coins-and-ferries","Coins and small ferries on black water",t_coins),("ships-and-horses","Vase bands with ships, waves and wooden horses",t_bands)]
# =============== LOOPS (SMIL, no script) ===============
def disc(body,ring): return circle(400,400,392,INK)+circle(400,400,380,ring)+clip(ell(400,400,362,362),body)+circle(400,400,362,"none",1,f'stroke="{INK}" stroke-width="8"')
ease=lambda t: t*t*(3-2*t)
def keyed(K,n=48):
    """Sample eased key values [(time 0..1, value)] at n+1 even steps."""
    o=[]
    for i in range(n+1):
        t=i/n; j=max(q for q in range(len(K)) if K[q][0]<=t+1e-9); j=min(j,len(K)-2); (a,va),(b,vb)=K[j],K[j+1]; o.append(va+(vb-va)*ease((t-a)/(b-a)))
    return o
def l_tantalus():
    T=8; hz=430; A=N.man(dict(hip=(0,-52),lean=-4,head=-24,hand1=(25,-109),hd1=-62,hand2=(-24,-66),hd2=70,foot1=(9,0),foot2=(-9,0)),col="#8c6a4a"); B=N.man(dict(hip=(-8,-44),lean=58,bend=5,head=-4,hand1=(28,-26),hd1=60,hand2=(24,-24),hd2=70,foot1=(12,0),foot2=(-18,0),fa2=10),col="#8c6a4a"); s=4.6; y=hz+87*s
    pa=[f"{v:.2f}" for v in keyed([(0,1),(0.42,1),(0.5,0),(0.92,0),(1,1)])]; pb=[f"{1-float(v):.2f}" for v in pa]; wt=keyed([(0,0),(0.5,0),(0.74,330),(0.88,330),(1,0)]); bt=keyed([(0,0),(0.12,0),(0.34,-150),(0.48,-60),(1,0)]); u,d=lin([(0,"#2f8583",0.55),(1,"#0b2c36",0.96)])
    body=sky(800,800,[(0,"#0f343c",1),(0.5,"#3d7f7a",1),(0.62,"#f0d398",1),(1,"#8a7a58",1)])+rect(0,740,800,80,"#6b5a40")+g(f'<g>{anim("opacity",pa,T)}{put(350,y,A,s)}</g><g opacity="0">{anim("opacity",pb,T)}{put(350,y,B,s)}</g>')+f'<g>{motion([(0,v) for v in wt],T)}{d}{rect(0,hz,800,500,u)}{water(800,hz+4,260,4,["#9fd6cc","#5fb0ab"],26)}{line(f"M0 {hz}H800",5,"#dff3ea",0.8)}</g>'+f'<g>{motion([(-v*0.2,v) for v in bt],T)}{g(bough(N,3,5,430,bend=40),"translate(800 170) scale(1.05)")}</g>'
    return disc(body,"#1f5f63")
def l_loom():
    T=12; i=uid(); hh=keyed([(0,70),(0.5,440),(1,70)],60); nt=[f"{v:.2f}" for v in keyed([(0,0),(0.42,0),(0.52,1),(0.92,1),(1,0)],60)]; L=lambda k: g(loom(N,k,w=330,h=470),"translate(400 690) scale(1.22)")
    b=sky(800,800,[(0,"#f6d998",1),(1,"#f3e6c2",1)])+rect(0,650,800,200,"#d9b57c")+f'<g opacity="0">{anim("opacity",nt,T)}{sky(800,800,[(0,"#0b1430",1),(1,"#22345c",1)])}{rect(0,650,800,200,"#1c2340")}{moon(660,190,34)}{glow(130,420,260,"#ffb04a",0.7)}</g>'+f'<g opacity="1">{anim("opacity",[f"{1-float(v):.2f}" for v in nt],T)}{circle(660,190,42,"#fff3c4",1,"stroke=%s#d98a3a%s stroke-width=%s4%s"%((chr(34),)*4))}</g>'+L(0.02)
    return disc(b+f'<defs><clipPath id="{i}"><rect x="0" y="0" width="800" height="200">{anim("height",[f"{100+v:.1f}" for v in hh],T)}</rect></clipPath></defs><g clip-path="url(#{i})">{L(0.94)}</g>',"#8c2a3a")
def l_charon():
    T=6; n=48; bob=[(0,5*math.sin(TAU*i/n)) for i in range(n+1)]; s=4.4; x,y=400,560; W=lambda y_,c,k,q: f'<g>{motion([(0,0),(-64*k,0)],T)}{waves(-80,1100+64*k,y_,40,c,q)}</g>'
    sh=put(x-24*s,y-6*s,charon(N),s*0.98)+put(x+10*s,y-4*s,soul(N,0.95,0.86,True,2),s*0.9)+put(x+31*s,y-4*s,soul(N,0.8,0.8,False,6),s*0.86)+put(x,y,boat(0,0,1,"#4a2f1e",INK,N.red,CREAM),s); cx,cy=x+10*s+28*0.86*s*0.9,y-4*s-68*0.86*s*0.9
    return disc(sky(800,800,[(0,"#060b10",1),(0.45,"#12282d",1),(0.7,"#3f6a63",1),(1,"#0a161b",1)])+W(540,"#2f5a58",2,1)+f'<g>{motion(bob,T)}{glow(cx,cy,230,"#ffcf6e",0.6)}{sh}{glow(cx,cy,70,"#ffe7a0",1)}{obol(cx,cy,14)}</g>'+rect(0,592,800,220,"#0f2a30")+W(602,"#6fa39a",3,1)+W(664,"#4f8580",4,1)+W(726,"#2f5a58",5,1),"#24484a")
def l_ship():
    T=10; O=plank_order(); n=13; K=lambda j: f"{0.06+0.72*j/n:.4f}"; old="#5b4a42"; b=""
    for j in range(n): c=O[j*5:(j+1)*5]; b+=f'<g opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;{K(j)};0.8600;0.9900;1" calcMode="discrete" dur="{T}s" repeatCount="indefinite"/>'.replace('0;1;1;0;0','0;1;1;1;0')+"".join(pcell(N,p,q,"#e0aa62",False) for p,q in c)+'</g>'
    aged=anim("opacity",[f"{v:.2f}" for v in keyed([(0,0),(0.84,0),(0.97,1),(1,1)],60)],T); hull=clip(HULL,planks(N,0,old)+b+f'<g opacity="0">{aged}{planks(N,0,old)}</g>')
    sc=g(path(HULL,N.d,INK,5)+hull+path(HULL,"none",INK,5)+path(sm([(226,-44),(246,-56),(268,-42),(246,-32)]),CREAM,INK,3)+circle(248,-44,6.5,INK)+"".join(path(f"M{x} 26L{x-16} 88H{x+18}Z",N.d,INK,3.4) for x in(-200,-100,0,100,200))+rect(-270,86,560,14,N.d,3,1,f'stroke="{INK}" stroke-width="3"'),"translate(394 520) scale(0.92)")
    return disc(sky(800,470,[(0,"#7fb0bd",1),(1,"#f3e7c6",1)])+rect(0,470,800,60,"#4c93a0")+rect(0,526,800,300,"#e0c79a")+line("M0 526H800",4)+sc,"#2f6f78")
def l_feathers():
    w,h=1920,1080; sx,sy=w-170,150; hz=900; u,d=rad([(0,"#fff8d8",1),(0.18,"#ffdf8a",1),(0.45,"#f2b15c",1),(0.75,"#7fb0ae",1),(1,"#2b6c86",1)]); r=random.Random(8); b=d+rect(0,0,w,h,"#2b6c86")+circle(sx,sy,w*0.95,u)+rays_(sx,sy,130,1500,72,"#fffbe6",0.28,5)+circle(sx,sy,106,"#fffbe6",1,'stroke="#d98a3a" stroke-width="4"')+swell(w,hz,h-hz+60,("#4c93a0","#123c54"),INK,6,6,15,150,"#e6f4ea"); o=""
    for i in range(16): x=r.uniform(380,1850); s_=r.uniform(0.7,1.5); dx=r.uniform(-220,-60); o+=f'<g><animateTransform attributeName="transform" type="translate" from="{x:.0f} -140" to="{x+dx:.0f} {h+60}" dur="12s" begin="-{(i*12/16):.2f}s" repeatCount="indefinite"/><g><animateTransform attributeName="transform" type="rotate" values="{-30+i*7};{24+i*7};{-30+i*7}" dur="{[4,6,3][i%3]}s" repeatCount="indefinite"/>{feather(-40*s_,0,0,s_,N)}</g></g>'
    return b+o
LOOPS=[("water-and-branch","Loading animation: he reaches, the branch lifts; he bends, the water sinks",l_tantalus,(800,800)),("weave-and-unweave","Loading animation: the cloth grows by day and shrinks by night",l_loom,(800,800)),("ferry-crossing","Loading animation: the ferry crosses with its lit coin",l_charon,(800,800)),("plank-by-plank","Loading animation: planks are replaced until the new ship is an old ship again",l_ship,(800,800)),("falling-feathers","Animated background: feathers drift past the sun",l_feathers,(1920,1080))]
# =============== output ===============
TYPES=["plates","moments","friezes","scenes","elements","posters","patterns","loops"]
VAL=dict(zip([p[0] for p in PLATES],([RA,WI],[CU,IE],[RA,LE],[RA,GR],[RA,CU],[TC,HE],[TR,RA],[IE,CO],[RA,LE],[TC,TR],[IE,WI],[TR,TC])))
def once(s):
    """A figure drawn twice (outline, then body) repeats its clip paths. Keep the first of each id."""
    seen=set()
    def keep(m):
        if m[1] in seen: return ""
        seen.add(m[1]); return m[0]
    return re.sub(r'<defs><clipPath id="([^"]+)">(?:(?!</defs>).)*</clipPath></defs>',keep,s,flags=re.S)
def build(only=()):
    index=json.load(open(OUT+"/kit.json")) if only and os.path.exists(OUT+"/kit.json") else []; index=[r for r in index if r["type"] not in only]
    for t_ in(only or TYPES): shutil.rmtree(f"{OUT}/{t_}",ignore_errors=True)
    def write(sub_,name,w,h,fn,desc,use,values,form="",**kw):
        if only and sub_ not in only: return
        os.makedirs(f"{OUT}/{sub_}",exist_ok=True); reset(); fname=f"{name}{'--'+form if form else ''}.svg"; open(f"{OUT}/{sub_}/{fname}","w",encoding="utf-8").write(once(share(svg(w,h,fn()))))
        index.append(dict(file=f"{sub_}/{fname}",name=name,type=sub_,form=form or sub_,width=w,height=h,description=desc,culture_values=list(dict.fromkeys(values)),suggested_use=use,origin="original artwork generated by tools/myths_kit.py",**kw))
    TQ=dict(red="Attic red-figure",black="Attic black-figure",white="Attic white-ground")
    for i,(n,t,sub_,gr,fn,ac,icn) in enumerate(PLATES): write("plates",f"{i+1:02d}-{n}",1200,1200,lambda: plate(i+1,t,sub_,gr,fn(),ac,icn()),f"{t}: {sub_}","story card, chapter opener, print, course module cover",[WI]+VAL[n],myth=n,theme=THEMES[i])
    for i,(n,T,L) in enumerate(MOMENTS):
        for j,(m,t,fn) in enumerate(L): write("moments",f"{i+1:02d}-{n}-{j+1}-{m}",1200,1200,lambda: vase(T,fn(T),i*3+j+1),t,"story panel, slide, social post",VAL[n]+[HE],myth=n,step=j+1,technique=TQ[T.name])
        write("friezes",f"{i+1:02d}-{n}",3600,1200,lambda: "".join(g(vase(T,L[j][2](T),i*3+j+1),f"translate({j*1200} 0)") for j in range(3)),f"{PLATES[i][1]} in three pictures","page header, corridor strip, slide",VAL[n]+[HE],myth=n,technique=TQ[T.name])
    for n,d,fn in SCENES: write("scenes",n,1920,1080,lambda: fn(1920,1080,True),d,"login or title background: art right, form left",VAL[n],"desktop",myth=n); write("scenes",n,1080,1920,lambda: fn(1080,1920,False),d,"mobile splash: art top, form bottom",VAL[n],"mobile",myth=n)
    for gr,n,d,fn in ELEMENTS: write("elements",n,1000,1000,fn,d,"transparent piece for scenes, slides and stickers",VAL[gr],myth=gr)
    for n,d,fn,(w,h) in POSTERS: write("posters",n,w,h,fn,d,"poster, cover or slide",[WI,HE])
    for n,d,fn in PATTERNS: write("patterns",n,800,800,fn,d,"seamless tile for backgrounds and print",[HE,CU])
    for n,d,fn,(w,h) in LOOPS: write("loops",n,w,h,fn,d,"loading animation" if w==800 else "animated background",[CU,WI])
    index.sort(key=lambda r: TYPES.index(r["type"])); json.dump(index,open(OUT+"/kit.json","w"),indent=1,ensure_ascii=False); print(len(index),dict(collections.Counter(r["type"] for r in index)))
if __name__=="__main__" and len(sys.argv)>2 and sys.argv[2]=="test":
    for q in sys.argv[4:]:
        k,i=q[0],int(q[1:]); reset(); W_,H_=1200,1200; fn=(lambda: plate(i+1,*PLATES[i][1:4],PLATES[i][4](),PLATES[i][5],PLATES[i][6]())) if k=="p" else (lambda: vase(MOMENTS[i//3][1],MOMENTS[i//3][2][i%3][2](MOMENTS[i//3][1]),i+1))
        if k in "dv": W_,H_=(1920,1080) if k=="d" else (1080,1920); fn=lambda: SCENES[i][2](W_,H_,k=="d")
        open(f"{sys.argv[3]}/{k}{i:02d}.svg","w").write(share(svg(W_,H_,fn())))
elif __name__=="__main__": build(tuple(sys.argv[2:]))
