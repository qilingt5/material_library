"""Eight plates for the eight parts of Qian Mu's Outline of National History (1940), Shang-Zhou to Qing.
The division into eight parts is his; the scenes, titles and wording are ours. Each plate carries a line from a text of (or about) its own time."""
from guoshi_art import *
from china_houses import keyband
def sparks(x,y,n,seed,r=60,c="#ffd98a"): q=rnd(seed); return "".join(circle(x+q.uniform(-r,r),y-q.uniform(0,r*2.2),q.uniform(1.4,3.2),c,round(q.uniform(0.4,0.9),2)) for _ in range(n))
def ground(w,y,h,c,c2,seed=1,n=60): r=rnd(seed); return rect(-10,y,w+20,h-y,c)+"".join(path(f"M{f(x)} {f(q)}q{f(r.uniform(14,40))} -5 {f(r.uniform(40,90))} 0",stroke=c2,w=2.4,op=0.7) for x,q in((r.uniform(0,w),y+12+(h-y)*r.random()**1.3) for _ in range(n)))
def tuft(x,y,s=1,c="#7f9a58"): return "".join(path(f"M{f(x)} {f(y)}q{f(k*3*s)} {f(-9*s)} {f(k*8*s)} {f(-(20-abs(k)*4)*s)}",stroke=INK,w=3.6*s)+path(f"M{f(x)} {f(y)}q{f(k*3*s)} {f(-9*s)} {f(k*8*s)} {f(-(20-abs(k)*4)*s)}",stroke=c,w=2*s) for k in(-2,-1,0,1,2))
def flag_(x,y,h,c): return line(f"M{f(x)} {f(y)}V{f(y-h)}",4.6,INK)+line(f"M{f(x)} {f(y)}V{f(y-h)}",2,WDL)+shp(f"M{f(x)} {f(y-h+3)}q12 -7 22 0t20 -1v{h*0.4:.1f}q-10 7 -20 1t-22 0Z",c,2.6)
def wallrun(x,y,w,h,c=LOE,gate=None,seed=1,tw=True): # rammed-earth city wall with battlements
    b=ram(x,y-h,w,h,c,seed)+"".join(shp(rr(x+i*22,y-h-13,14,14,0),c,2.6) for i in range(int(w/22)+1))
    if gate is not None: G=x+gate; b+=shp(f"M{G-60} {y}L{G-52} {y-h-22}H{G+52}L{G+60} {y}Z",mix(c,LOED,0.3),3.6)+shp(f"M{G-22} {y}V{y-h*0.52}A22 24 0 0 1 {G+22} {y-h*0.52}V{y}Z","#3a2a24",3.4)+(rect(G-40,y-h-58,80,38,CIND)+line(f"M{G-40} {y-h-22}V{y-h-58}H{G+40}V{y-h-22}",3)+roof(G-44,y-h-56,88,32,14,16,7,TIL,ridge=7,ln=3) if tw else "")
    return b
# 1 =============== the king gives land and people ===============
def g_zhou():
    b=sky(W0,520,[(0,"#e8b98a",1),(0.55,"#f4dcb0",1),(1,"#f8eccb",1)])+circle(150,170,50,CIN,1,f'stroke="{INK}" stroke-width="3.4"')+path(hills(W0,330,60,3,8),"#c9a37a",INK,2.2)+fogbank(W0,330,90,"#fbeecb",0.8,4)+wallrun(-20,470,1120,80,mix(LOE,"#ffffff",0.12),None,3)
    b+=rect(-10,470,W0+20,H0,"#d9c08c")+ground(W0,470,H0,"#dcc592","#b9955e",3,50)
    b+=ram(110,520,860,96,mix(LOE,"#b98a5a",0.2),5)+shp("M96 506H984V526H96Z",mix(LOE,"#ffffff",0.2),3.6)+"".join(shp(f"M{420-i*16} {526+i*18}H{660+i*16}V{546+i*18}H{420-i*16}Z",mix(LOE,"#ffffff",0.28-i*0.05),3.2) for i in range(5))
    b+=rect(170,230,740,280,"#e9dcbc")+"".join(col_(x,214,508,24,CIND) for x in(180,330,750,900))+line("M170 300H910",3,CIND,0.5)
    b+=shp(rr(424,262,232,216,3),"#7a2f28",5)+shp(rr(436,274,208,192,2),"#241f24",3)+"".join(g(line("M0 -44V50",7,GAM)+shp("M-3 -40C-34 -44 -40 -18 -36 4C-24 -6 -12 -8 -3 -8Z",GLD,2.6),f"translate({x} 366)") for x in(480,544,608))+shp("M408 476H672V488H408Z",WDD,3.4)     # the screen with axes behind the ruler
    b+=thatch(140,226,800,150,56,150,"#b9945a",4,5)+shp(rr(268,62,544,18,5),"#7a5a3a",4)+"".join(shp(rr(x,54,12,34,2),"#8f6b44",3) for x in(300,420,540,660,776))
    b+=mat(420,512,250,24)+per(540,506,262,"crown",beard=True,garb="robe",top="#2b2a36",trim=CIN,wide=True,sash=GAM,h1=(24,-62),h2=(20,-58),front=o_("M23 -62L34 -86L38 -84L29 -60Z",MALL,0.9),mid=o_("M-4 -36L8 -36L10 -8L-4 -8Z",CIN,0.8)+path("M3 -33V-12",stroke=GAM,w=1))
    b+=per(250,506,230,"bian",top=OCHD,trim=GAM,wide=True,beard=True,age=2,h1=(20,-58),h2=(14,-54),front=g(slips_(0,0,0.3,7),"translate(24 -62)"))+per(850,506,226,"bian",flip=True,top="#4d6b63",trim=GAM,wide=True,h1=(16,-54))
    b+=per(716,640,268,"bian",flip=True,top=CIND,trim=GAM,wide=True,sash=GAM,beard=True,lean=20,hip=(-4,-48),h1=(30,-54),h2=(28,-50),p1=(6,0),p2=(-6,0))
    b+=ding(86,816,0.92,steam_=True)+ding(256,828,0.76,steam_=True)+ding(398,834,0.62)+ding(512,838,0.5)+ding(604,840,0.4)
    b+=chariot(850,826,1.75,crew=g(folk(top=AZD,garb="short",head="topknot",h1=(18,-62),h2=(16,-58),bottom=HEMP),"translate(-14 -42) scale(1.22)")+line("M10 -114C50 -108 96 -100 150 -84",1.2))
    return b+tuft(700,850)+tuft(24,850,1.2)
# 2 =============== teaching leaves the court ===============
def g_school():
    b=sky(W0,560,[(0,"#a9cdd0",1),(1,"#f5ecd0",1)])+cloud(200,110,0.9,WH,INK,2.4)+cloud(560,70,0.6,WH,INK,2.4)+path(hills(W0,360,70,8,7),"#9fb59a",INK,2.2)+fogbank(W0,350,90,WH,0.75,6)
    b+=wallrun(560,466,560,84,LOE,250,2)+"".join(flag_(x,y+60,74,c) for x,y,c in((620,316,CIN),(700,316,GAM),(930,316,AZ),(1010,316,CIN)))+chariot(650,488,0.62)+chariot(500,490,0.58)+"".join(put_(x,488,62,top=c,bottom=HEMP,head="cloth",hc=c,front=line("M12 -56V-120",2,INK)+line("M12 -56V-120",1,WDL)+o_("M9 -118L12 -132L15 -118Z",BRZL,0.6)) for x,c in((330,CIND),(364,AZD),(398,CIND),(432,AZD)))
    b+=ground(W0,492,H0,"#bccb8f","#8fae5d",6,70)+path("M-20 560C260 500 620 540 1100 520V880H-20Z","#c9d49c",INK,3.4)+"".join(tuft(x,y,1.1) for x,y in((40,700),(1030,600),(980,850),(420,860),(60,850),(660,590)))
    b+="".join(blob(x,y,rx,ry,"#f3cfc4",i+3,2.4) for i,(x,y,rx,ry) in enumerate(((60,60,130,70),(210,40,150,70),(360,70,120,60),(110,130,110,50),(300,130,110,46))))+apricot(150,640,640,5,"#f0b4a8")+"".join(circle(x,y,3.6,"#f0c0b4",1,f'stroke="{INK}" stroke-width="1"') for x,y in((90,690),(230,660),(300,720),(180,760),(360,640),(420,700),(520,640)))
    b+=mat(150,740,330,40)+sitk(270,728,370,"wrap",beard=True,age=2,hatc="#6b5a48",top="#7a4f3a",trim=SH,sash=GAM,h1=(27,-40),h2=(18,-26),tilt=6)+lowt(330,744,150,36)+slips_(410,672,0.9,9)+slips_(452,684,0.7,open_=False)
    b+=zither(116,784,190,-4)
    P=[(620,664,230,MAL,"cloth",OCH,{}),(760,652,220,AZ,"topknot",CIN,{}),(900,668,226,"#b9683f","cloth",AZD,{}),(690,800,268,OCH,"cloth",SH,dict(h1=(22,-34),front=g(slips_(0,0,0.28,8),"translate(24 -36)"))),(860,812,262,"#6d5f86","topknot",GAM,dict(h1=(19,-42),h2=(20,-24)))]
    b+="".join(mat(x-78*h/230,y+5,150*h/230,18,"#d2bf95",OCHD)+sitk(x,y,h,None,flip=True,top=c,head=hd,hc=hc,**k) for x,y,h,c,hd,hc,k in P)
    b+=put_(1012,786,330,flip=True,top="#a9895a",bottom=HEMP,head="hat",roll=True,bare=True,patch=True,h1=(14,-54),h2=(6,-50),p1=(10,0),p2=(-6,0),back=line("M20 -96L-14 -4",3,INK)+line("M20 -96L-14 -4",1.7,WDL),lean=6)
    return b
# 3 =============== the Imperial Academy and the stone classics ===============
CONF="學而時習之不亦說乎有朋自遠方來不亦樂乎人不知而不慍不亦君子乎其為人也孝弟而好犯上者鮮矣"
def g_han():
    b=sky(W0,560,[(0,"#8fbccb",1),(0.7,"#f0e2bd",1),(1,"#f6ebcd",1)])+cloud(410,90,0.8,WH,INK,2.4)+path(hills(W0,360,50,5,9),"#a9b89c",INK,2.2)+fogbank(W0,350,80,WH,0.7,2)
    b+=wallrun(-20,470,1120,70,mix(LOE,"#ffffff",0.1),None,4)+que(92,486,1.12)+g(que(0,0,1.12),"translate(1000 486) scale(-1 1)")
    b+=rect(-10,480,W0+20,H0,"#cdbb93")+paving(W0,480,H0,"#cdbb93","#9c8a62",6,520)
    b+=shp("M214 330H884L914 300H184Z","#6b4a34",3.4)+roof(196,306,706,70,24,34,10,TIL,ridge=12,ends="plain")+"".join(col_(x,328,560,15,CIND) for x in(214,548,884))
    for i,x in enumerate((290,390,490,606,706,806)): b+=stele(x,556,82,190,i+1,mix("#8d938f",("#ffffff","#15161a")[i%2],0.08),CONF[i*5:]+CONF[:i*5],9)
    wt=lambda t=0: g(o_("M-9 -4L9 -7L10 -1L-8 2Z","#e2c98a",0.8)+path("M-6 -3L7 -5M-5 -0.6L8 -3",stroke=INK,w=0.4),"translate(24 -60)")
    br=line("M24 -66L31 -80",1.5,WDL)+o_("M30 -78l3 -5l0.6 6Z",INK,0.4)
    b+=per(330,632,250,"jinxian",beard=True,top=OCH,trim=GAM,wide=True,h1=(22,-72),h2=(24,-58),front=line("M22 -72L30 -84",1.5,WDL),back=wt())+per(470,640,244,"jinxian",flip=True,top=MALD,trim=SH,wide=True,h1=(24,-60),h2=(20,-54),front=wt())
    b+=per(640,634,250,"jinxian",top=CIND,trim=GAM,wide=True,beard=True,age=2,h1=(28,-84),h2=(14,-52))+per(772,640,240,None,flip=True,head="cloth",hc=AZD,top=AZ,trim=SH,h1=(20,-62),h2=(24,-56),front=g(slips_(0,0,0.26,7),"translate(24 -60)"))
    b+=mat(330,806,230,34)+sitk(414,796,296,"jinxian",top="#5b6f8c",trim=SH,sash=CIN,h1=(24,-32),h2=(24,-24),front=line("M25 -33L30 -46",1.4,WDL),beard=True)+lowt(448,806,150,34)+slips_(520,742,0.8,9)+"".join(slips_(x,y,0.7,open_=False) for x,y in((612,798),(640,804),(626,780)))
    b+=g(oxcart(0,0,1.5),"translate(836 838)")+put_(720,846,250,top=HEMP,bottom=IND,head="cloth",hc=CIN,h1=(16,-60),h2=(10,-52),p1=(10,0),p2=(-10,0))
    b+=kid(256,820,190,garb="short",top=GAM,bottom=AZ,h1=(16,-60),h2=(20,-58),front=g(slips_(0,0,0.34,open_=False),"translate(20 -62)"))+per(110,824,300,"jinxian",top="#4a4458",trim=GAM,wide=True,beard=True,h1=(20,-60),h2=(14,-54))
    return b
# 4 =============== the New Pavilion ===============
def g_jin():
    b=sky(W0,430,[(0,"#6f7fa3",1),(0.55,"#e0a888",1),(1,"#f4d6a6",1)])+circle(600,250,44,CIN,1,f'stroke="{INK}" stroke-width="3.2"')+"".join(path(f"M{x} {y}q12 -12 22 0q10 -12 22 0",stroke=INK,w=3) for x,y in((420,120),(470,144),(516,118),(566,148),(380,150)))+path(hills(W0,330,46,8,11),"#8d86a0",INK,2)+fogbank(W0,330,70,"#f7dcb4",0.8,3)
    b+=water(W0,350,240,7,["#f7dcb4","#8fa6b8","#56758f"],100)+rect(0,350,W0,240,"#7f9bb0",0,0.18)+g(junk(0,0,0.4),"translate(780 446)")+g(barge(0,0,0.36),"translate(520 420)")+g(junk(0,0,0.24),"translate(300 392)")
    b+=path("M-20 560C160 500 420 556 640 540S960 580 1100 548V900H-20Z","#a9b27c",INK,4)+ground(W0,612,H0,"#a9b27c","#7f8a55",4,70)
    b+=kiosk(196,590,1.18,"#5b5a66","#7a3b2f")+signb(196,350,96,38,"新亭")+willow(1010,640,560,5,"#a9b26a",lean=-10)
    b+=mat(340,720,560,56)
    b+=sitk(440,684,286,"cage",top="#d8d2c0",trim=CIND,h1=(17,-56),h2=(10,-24),tilt=22,beard=True,eyes="shut",smile=-0.6)                    # sleeve raised to the face
    b+=sitk(610,676,280,None,head="topknot",hc=GAM,top="#8a94ac",trim=SH,h1=(20,-28),beard=True,tilt=12,eyes="shut",smile=-0.7)
    b+=sitk(818,690,286,"wrap",flip=True,hatc="#7a6a58",top=MAL,trim=SH,beard=True,age=2,tilt=10,smile=-0.6)
    b+=lowt(620,730,120,28,"#5a2f26")+em(jar_ewer(),652,664,0.085)+em(ear_cup(),706,684,0.05)
    b+=per(290,800,390,"cage",top=CIND,trim=SH,wide=True,sash=GAM,beard=True,h1=(26,-70),h2=(12,-54),smile=-0.2,front=g(whisk(30),"translate(27 -70)"))
    b+=sitk(560,836,310,"wrap",flip=False,hatc="#54607a",top="#b98a55",trim=SH,beard=True,h1=(19,-30),tilt=8)+slips_(700,824,0.7,open_=False)
    b+=oxcart(850,838,1.36)+"".join(tuft(x,y,1.2,"#8a9a55") for x,y in((40,840),(150,860),(470,858),(760,850),(1050,700)))
    return b
def jar_ewer(): # celadon ewer with a chicken-head spout
    return line("M640 210C800 180 830 420 700 520",44,INK)+line("M640 210C800 180 830 420 700 520",26,CELA)+shp("M430 200H610V340C720 400 770 500 750 630C735 740 660 810 610 840H430C370 810 300 740 288 630C270 500 320 400 430 340Z",CELA,10)+shp(rr(400,170,240,46,8),mix(CELA,"#ffffff",0.25),9)+shp("M330 420C270 400 262 340 292 312C300 280 340 276 356 300C372 330 384 380 392 400Z",CELA,9)+shp("M290 330L246 340L288 356Z",CELD,6)+shp("M296 308C290 280 312 268 322 284C332 264 352 276 346 300Z",CELD,6)+circle(318,326,8,INK)+path("M330 520Q520 580 710 520M320 560Q520 620 722 560",stroke=CELD,w=7)
# 5 =============== the list goes up ===============
def peony(x,y,s=1,c="#d9604a"): return g("".join(circle(18*math.cos(TAU*i/7),15*math.sin(TAU*i/7),12,mix(c,"#ffffff",0.1*(i%3)),1,f'stroke="{INK}" stroke-width="2.4"') for i in range(7))+circle(0,-2,12,mix(c,INK,0.12),1,f'stroke="{INK}" stroke-width="2.4"')+circle(0,-2,4.4,GAM)+path("M-20 16C-44 8 -52 24 -40 32C-28 32 -20 26 -14 18ZM20 16C44 8 52 24 40 32C28 32 20 26 14 18Z",MALD,INK,2.4),f"translate({f(x)} {f(y)}) scale({f2(s)})")
def roll_(x,y,w,h,seed=1,head_t=""): # part of the yellow list
    r=rnd(seed); return shp(rr(x,y,w,h,0),"#ecc866",3)+(text(head_t,"ming",34,x+w/2,y+44,CIND,0.1) if head_t else "")+"".join(line(f"M{f(x+w-14-i*15)} {f(y+(62 if head_t else 16))}V{f(y+h-14-r.uniform(0,40))}",5,INK,0.8,'stroke-dasharray="7 6"') for i in range(int((w-14)/15)))
def g_tang():
    b=sky(W0,520,[(0,"#7fb6cf",1),(1,"#f8ecd0",1)])+cloud(420,84,0.8,WH,INK,2.4)+cloud(700,150,0.6,WH,INK,2.4)+path(hills(W0,350,40,6,9),"#9fb8a8",INK,2)+fogbank(W0,340,70,WH,0.7,3)+pagoda(150,484,0.72)
    b+=wallrun(-20,486,240,60,"#d9b98a",None,3)+leafy(292,500,150,3,MAL)+leafy(20,500,170,6,MALD)
    b+=rect(330,250,780,250,"#c4574b")+rect(330,430,780,70,"#e6d8b6")+line("M330 430H1110",3)+roof(330,250,790,58,4,26,6,TIL,ridge=11)
    b+=roll_(420,274,120,190,1,"金榜")+"".join(roll_(540+i*96,274,96,190,i+2) for i in range(3))
    b+=rect(-10,500,W0+20,H0,"#dcc79a")+paving(W0,500,H0,"#dcc79a","#b39a66",7,560)
    X=[(388,560,196,MAL,"tang",0,{}),(456,570,200,"#8a94ac","tang",0,dict(h1=(24,-86))),(536,562,196,OCH,"tang",1,{}),(606,574,204,AZ,"tang",0,dict(h1=(26,-80),beard=True)),(690,564,196,"#6d5f86","tang",0,dict(beard=True,age=2)),(770,574,204,SH,"tang",1,dict(h1=(22,-88))),(842,562,196,CIND,"tang",1,{}),(910,576,204,MALD,"tang",1,dict(h1=(16,-64),beard=True))]
    b+="".join(per(x,y,h,hat,bool(fl),top=c,trim=c if c!=SH else GAM,sash="#2a2223",**k) for x,y,h,c,hat,fl,k in X)
    b+=per(1010,690,290,"tang",flip=False,top="#c9beab",trim="#c9beab",sash="#2a2223",tilt=26,lean=8,eyes="shut",smile=-0.8,h1=(8,-46),h2=(10,-44),p1=(10,0),p2=(-8,0))                                      # one who is not on the list
    hs=horse_("#e6dcc8","#5a4a40",saddle=MAL,trap=CIN,step=True); b+=g(hs,"translate(300 820) scale(2.55)")+g(per(0,0,300,"tang",garb="short",bottom="#e9dcc0",top=CIN,trim=CIN,sash="#2a2223",seat=True,hip=(0,-46),p1=(15,-12),p2=(12,-16),h1=(28,-54),h2=(24,-50),smile=1.5,front=g(peony(0,0,0.26),"translate(-6 -98)")),"translate(300 758)")
    b+=line("M386 596C420 590 440 570 470 566",3)
    b+=kid(560,800,220,top=GAM,bottom=AZ,h1=(18,-88),h2=(10,-60),p1=(12,0),p2=(-10,0),smile=1.3)+put_(868,802,250,top=MALD,bottom=OCHD,head="hat",hc="#e9dcc0",beard=True,h1=(18,-66),h2=(12,-54),p1=(10,0),p2=(-10,0))+g(camel_(),"translate(790 850) scale(1.8)")
    b+=peony(56,820,1.3)+peony(120,848,1.1,"#e9b8b0")+peony(20,850,1,"#e9b8b0")+peony(1040,836,1.2)
    b+="".join(g(path("M0 0C6 -10 18 -8 16 2C12 8 4 6 0 0Z","#f0c0b4",INK,1.2),f"translate({x} {y}) rotate({a})") for x,y,a in((420,640,20),(500,690,80),(640,660,140),(700,720,30),(200,560,60),(460,740,10),(960,620,100)))
    return b
# 6 =============== night reading in a temple ===============
def g_song():
    b=rect(0,0,W0,H0,"#7c6a5e")+speckle(W0,620,5,160,["#5d4a40","#a8937e"],(1,3),(0.08,0.3))
    b+=clip("M60 90H560V470H60Z",sky(600,480,[(0,"#1d2a48",1),(1,"#6d7c9a",1)])+moon(190,250,34)+path(hills(620,330,90,4,5),"#c9d3dc",INK,2.6)+path(hills(620,400,50,9,6),"#e6ebea",INK,2.6)+g(tower_(0,0,0.42,mix(TIL,"#1d2a48",0.3),mix(CIND,"#1d2a48",0.35),"#f3c26a"),"translate(420 410)")+bare(100,470,230,8,"#3a3038",5,32,8,blossom="#d9604a",snow=True)+"".join(circle(x,y,s,WH,0.9) for x,y,s in [(rnd(i).uniform(60,560),rnd(i+50).uniform(90,470),rnd(i+9).uniform(1.6,4)) for i in range(70)]))
    b+="".join(line(f"M{x} 90V470",13,INK)+line(f"M{x} 90V470",8,WD) for x in(60,226,394,560))+"".join(line(f"M54 {y}H566",13,INK)+line(f"M54 {y}H566",8,WD) for y in(90,470))+"".join(lattice(66+i*168,100,150,74,"diamond",WD,"#e9d9ae",3,4,cell=24) for i in range(3))
    b+=beam("M-20 40H1100",36,"#5a3f30")+beam("M610 40V640M1040 40V640",26,"#5a3f30")
    b+=shp(rr(640,330,370,256,2),"#5a3a2a",4)+"".join(rect(652,342+r*80,346,70,"#2f211c")+"".join(bookflat(664+i*82,410+r*80,62,3+(i*3+r*2)%4,i+r*3) for i in range(4 if r<2 else 3)) for r in range(3))
    b+=rect(-10,600,W0+20,300,"#5d4638")+"".join(line(f"M-10 {y}H{W0+10}",2.4,"#3d2c23",0.7) for y in(640,700,780))+pool(520,470,640,"#ffb95a",0.62)+pool(520,520,240,"#ffe0a0",0.6)
    b+=stool(360,802,2.0)+per(356,802,480,None,head="cloth",hc="#e9dcc0",top="#6f8ba3",trim=SH,seat=True,hip=(-4,-33),p1=(20,0),p2=(12,0),h1=(27,-50),h2=(20,-49),tilt=12,wide=True,front="")
    b+=tbl(420,806,500,170,"#7a4a32")
    b+=shp("M470 628L640 618L664 640L476 648Z",WH,3)+"".join(line(f"M{492+i*20} {630-i*1.1:.1f}l3 12",2.4,INK,0.75) for i in range(8))+bookflat(712,636,66,4,2,1.1)+bookcover(752,556,0.86,"#35506e","春秋",-8)
    b+=g(shp("M-20 0H20L14 -10H-14ZM-4 -10V-44H4V-10ZM-24 -44H24C22 -54 -22 -54 -24 -44Z",IRON,3)+flame(4,-50,0.34),"translate(560 626)")
    b+=g(shp("M-66 -30H66C62 0 34 14 22 18H-22C-34 14 -62 0 -66 -30Z",CELA,4)+shp(ell(0,-30,66,16),mix(CELA,"#ffffff",0.25),3.6)+shp(ell(0,-30,54,11.5),"#efe9d8",2)+line("M-52 -30H52M-9 -41L9 -19",3.4,"#a99a7c"),"translate(846 622)")+line("M900 600L936 574M906 604L942 580",4,WDL)+shp(ell(784,634,26,8),PORC,2.6)+"".join(rect(772+i*8,628,5,5,MALD) for i in range(4))
    b+=cutblock(800,818,0.9)
    b+=jar(120,820,1.5,"#4d6b63")+"".join(line(f"M{112+i*9} 676L{100+i*16} 560",8,INK)+line(f"M{112+i*9} 676L{100+i*16} 560",5,"#efe6d2") for i in range(3))+g(shp("M-44 0H44L34 -46H-34Z",IRON,3.4)+"".join(circle(x,-48,9,c,1,f'stroke="{INK}" stroke-width="2"') for x,c in((-20,"#d9604a"),(0,"#f08a2e"),(20,"#d9604a"))),"translate(250 846)")+steam(250,780,0.6,0.4,2)
    return b
# 7 =============== an academy beside the canal ===============
def g_ming():
    b=sky(W0,480,[(0,"#8fc0c8",1),(1,"#f6ecd2",1)])+cloud(840,96,0.8,WH,INK,2.4)+path(hills(W0,320,46,9,9),"#9fb8a0",INK,2)+fogbank(W0,320,70,WH,0.75,5)
    b+=path("M560 392H1100V640H560Z","#9dbfc0",INK,3)+water(W0,392,150,5,["#e9efe0","#8fb3b8","#5b8d99"],70)+g(barge(0,0,0.62),"translate(1000 500)")+g(barge(0,0,0.5),"translate(800 452)")+g(barge(0,0,0.36),"translate(664 420)")+willow(1050,560,330,4,lean=-6)+path("M600 540C760 520 940 552 1100 536V640H600Z","#b9c792",INK,3.4)
    b+=rect(-10,600,W0+20,H0,"#cfc4a2")+paving(W0,600,H0,"#cfc4a2","#a3966c",4,420)
    b+=shp("M-20 596H676V620H-20Z","#b8b6a6",4)+rect(20,196,600,402,"#eee2c4")+"".join(lattice(40+i*128,240,96,196,"step",WD,"#f3e3b8",3,6,cell=24) for i in(0,4))+shp(rr(204,250,246,176,2),"#e9dcbc",3)+"".join(shp(rr(x,256,54,166,0),WH,2.4)+vtext(t,"kai",24,x+27,262,INK) for x,t in((386,"學而不厭"),(214,"誨人不倦")))+clip("M282 256H372V422H282Z",rect(282,256,90,166,"#dfe6d6")+path("M276 400L306 320L326 350L346 300L380 400Z",MALL,INK,2)+line("M290 410H364",2))
    b+="".join(col_(x,196,598,22,"#7a3b2f") for x in(30,176,478,622))+roof(0,196,652,112,26,34,14,TIL,ridge=16,ends="owl")+signb(326,206,130,40,"講堂")
    b+=lowt(262,598,170,70,"#7a4a32")+bookflat(284,522,44,3,3)+em(desk_set(),386,506,0.09)+per(342,596,250,"fang",top="#3f5f58",trim=SH,wide=True,beard=True,age=2,h1=(26,-80),h2=(14,-56))
    b+=per(110,598,220,"wusha",top=CIND,trim=SH,wide=True,beard=True,h1=(16,-56),mid=o_("M-2 -72H8V-61H-2Z",GAM,0.6))+per(560,598,216,"fang",flip=True,top="#5b6f8c",trim=SH,wide=True,h1=(16,-56))
    R=[(90,760,250,"fang",AZ,{},"robe"),(204,774,262,"fang","#6d5f86",dict(beard=True),"robe"),(332,764,250,None,OCH,dict(head="cloth",hc=IND,bottom=HEMP),"short"),(452,776,262,"fang",MAL,{},"robe"),(576,764,250,None,"#b9683f",dict(head="cloth",hc=OCHD,bottom=IND,beard="stubble"),"short")]
    b+="".join(bench(x-8,y+6,120,1.25)+per(x,y,h,ht,top=c,trim=SH,garb=gb,seat=True,hip=(-4,-31),p1=(20,0),p2=(13,0),h1=(22,-48),h2=(18,-46),**k) for x,y,h,ht,c,k,gb in R)
    b+=put_(760,812,330,flip=True,top="#a9895a",bottom=IND,head="hat",roll=True,h1=(16,-60),h2=(-10,-58),p1=(8,0),p2=(-10,0),back=line("M26 -74L-34 -66",3.4,INK)+line("M26 -74L-34 -66",2,WDL)+"".join(o_(f"M{x-9} -92H{x+9}L{x+7} -44H{x-7}Z","#8a6a43",0.9)+line(f"M{x-6} -90L{x-4} -46M{x} -90V-46M{x+6} -90L{x+4} -46",0.6) for x in(-30,)))
    b+=per(890,820,322,None,flip=True,garb="robe",top=IND,trim=SH,head="cloth",hc="#2b2a30",beard=True,h1=(18,-62),h2=(12,-50),front=em(abacus(),0,0,0.026).replace("translate(0 0)","translate(22 -66)",1))+kid(1000,826,220,flip=True,top=CIN,bottom=MAL,h1=(16,-60))
    return b
# 8 =============== steamers come to the coast ===============
def bund(x,y,w,h,c,n=3,m=3,dome=False): # arcaded treaty-port building
    b=rect(x,y-h,w,h,c)+line(f"M{x} {y}V{y-h}H{x+w}V{y}",3.4)+shp(rr(x-8,y-h-12,w+16,14,1),mix(c,"#ffffff",0.3),3)
    for j in range(m):
        for i in range(n): cw=w/n; X=x+i*cw+cw*0.24; Y=y-h+18+j*(h-14)/m; q=cw*0.52; hh=(h-14)/m*0.66; b+=shp(f"M{f(X)} {f(Y+hh)}V{f(Y+q/2)}A{f(q/2)} {f(q/2)} 0 0 1 {f(X+q)} {f(Y+q/2)}V{f(Y+hh)}Z","#4a5a6b",2.4)+line(f"M{f(X+q/2)} {f(Y+4)}V{f(Y+hh)}",1.6,WH,0.8)
        b+=line(f"M{x} {f(y-h+(j+1)*(h-14)/m+8)}H{x+w}",2.2)
    return b+(shp(f"M{x+w/2-34} {y-h-12}V{y-h-54}H{x+w/2+34}V{y-h-12}Z",c,3.2)+shp(f"M{x+w/2-34} {y-h-54}A34 40 0 0 1 {x+w/2+34} {y-h-54}Z",MALD,3.2)+line(f"M{x+w/2} {y-h-94}v-24",3)+circle(x+w/2,y-h-34,13,WH,1,f'stroke="{INK}" stroke-width="2.6"')+line(f"M{x+w/2} {y-h-34}v-8M{x+w/2} {y-h-34}h6",2) if dome else "")
def g_qing():
    b=sky(W0,480,[(0,"#8c93a8",1),(0.6,"#dcb79a",1),(1,"#f3dcb4",1)])+"".join(cloud(x,y,s,"#e9dccb",INK,2.2) for x,y,s in((300,80,0.8),(620,130,0.6)))+path(hills(W0,360,30,5,10),"#a39a9c",INK,2)
    b+=bund(20,420,150,150,"#cdb8a0",4,3)+bund(176,420,176,190,"#b98a72",4,3,True)+bund(358,420,120,130,"#d8cab0",3,2)+shop(482,420,130,110,40,TIL,"#d9c7a1",wood_=WDD)
    b+=water(W0,414,260,8,["#f3dcb4","#8a9fae","#4f6f86"],120)+smoke_(806,342,1.5,"#5a5258",0.55,34)+smoke_(824,270,1.2,"#6b6268",0.4,40)
    b+=g(junk(0,0,0.42),"translate(560 470)")+paddler(818,562,0.98)+g(junk(0,0,0.8),"translate(300 600)")+g(em(sampan(),0,0,0.17),"translate(620 604)")
    b+="".join(path(f"M{x} {y}q26 -9 52 0t52 0",stroke="#f3dcb4",w=3,op=0.8) for x,y in((640,594),(880,600),(120,620),(420,640),(980,570)))
    b+=shp("M-20 650H1100V676H-20Z","#c9c3b0",4)+rect(-10,676,W0+20,300,"#b5ad98")+brick(-10,678,W0+20,200,92,32,"#b5ad98",7,2,0.4)
    b+=tpole(60,690,430,1.5)+tpole(1026,690,330,1.3)+wire(60,284,1026,376,40)
    b+=per(420,834,390,"melon",q=True,top=AZD,trim=AZD,beard=True,h1=(24,-64),h2=(26,-60),tilt=10,front=g(paper_(34,26,"報"),"translate(29 -66) rotate(-6)"))+per(622,840,376,"melon",flip=True,q=True,top="#6d5f86",trim="#6d5f86",h1=(18,-54),h2=(14,-50),tilt=6)
    b+=per(290,846,360,"mandarin",q=True,top="#2c3f63",trim="#2c3f63",beard=True,age=2,h1=(16,-54),h2=(12,-50),mid=o_("M-4 -72H9V-59H-4Z",GAM,0.7)+o_("M-1 -69L6 -69L4 -62L-2 -62Z",WH,0.4)+"".join(circle(6-i*1.4,-79+i*3.4,1,CIN) for i in range(6)))
    b+=per(762,838,330,None,garb="dress",top=MAL,bottom=AZD,trim=SH,head="bun",h1=(18,-54),h2=(14,-50))+kid(846,846,226,top=CIN,bottom=IND,flip=False,h1=(20,-84),smile=1.2)
    b+=put_(150,842,330,top=HEMP,bottom=IND,head="hat",roll=True,bare=True,h1=(16,-86),h2=(-12,-84),p1=(12,0),p2=(-12,0),front=pole(o_("M-12 24H12V44H-12Z","#a9744a",0.9)+line("M-12 34H12M0 24V44",0.6)+path("M0 0L-11 24M0 0L11 24",stroke=OCHD,w=0.8),o_("M-12 24H12V44H-12Z","#a9744a",0.9)+line("M-12 34H12M0 24V44",0.6)+path("M0 0L-11 24M0 0L11 24",stroke=OCHD,w=0.8),L=34))
    b+=per(984,846,350,"melon",flip=True,q=True,top="#4d6b63",trim="#4d6b63",h1=(22,-74),h2=(26,-70),front=g(shp("M-3 -3L14 -7V1L-3 3Z",BRASS,0.9)+shp("M14 -8.6L24 -10.6V2.6L14 1Z",BRASS_L,0.9),"translate(12 -86)"))
    return b
# =============== frame ===============
def band_(k,x,y,w,h,c,fg=PAPER): # each period's own border
    m=y+h/2; R=lambda b: rect(x,y,w,h,c)+clip(f"M{x} {y}h{w}v{h}h{-w}Z",b)
    if k==0: return keyband(x,y,w,h,c,fg)
    if k==1: n=round(w/60); s=w/n; return R("".join(path(f"M{f(x+i*s)} {f(m)}c{f(s*0.2)} {-h*0.62:.1f} {f(s*0.42)} {-h*0.5:.1f} {f(s*0.42)} {-h*0.04:.1f}c0 {h*0.26:.1f} {f(-s*0.2)} {h*0.24:.1f} {f(-s*0.2)} 0M{f(x+i*s+s)} {f(m)}c{f(-s*0.2)} {h*0.62:.1f} {f(-s*0.42)} {h*0.5:.1f} {f(-s*0.42)} {h*0.04:.1f}c0 {-h*0.26:.1f} {f(s*0.2)} {-h*0.24:.1f} {f(s*0.2)} 0",stroke=fg,w=2.6) for i in range(n)))
    if k==2: n=round(w/90); s=w/n; return R("".join(path(f"M{f(x+i*s-4)} {f(y+h-7)}c{f(s*0.2)} 0 {f(s*0.2)} {-h*0.62:.1f} {f(s*0.4)} {-h*0.56:.1f}c{f(s*0.2)} 2 {f(s*0.14)} {h*0.44:.1f} {f(s*0.02)} {h*0.3:.1f}M{f(x+i*s+s*0.4)} {f(y+7)}c{f(s*0.3)} 0 {f(s*0.34)} {h*0.5:.1f} {f(s*0.6)} {h*0.54:.1f}M{f(x+i*s+s*0.62)} {f(y+h*0.45)}c{f(s*0.06)} {-h*0.36:.1f} {f(s*0.24)} {-h*0.2:.1f} {f(s*0.14)} 0",stroke=fg,w=2.6) for i in range(-1,n+1)))
    if k==3: n=round(w/40); s=w/n; return R(path(f"M{f(x)} {f(m)}"+"".join(f"q{f(s/2)} {(-1)**i*h*0.72:.1f} {f(s)} 0" for i in range(n)),stroke=fg,w=2.4)+"".join(g("".join(path(f"M0 0C{f(-3.4)} -5 {f(-2.6)} -11 0 {-h*0.44:.1f}C2.6 -11 3.4 -5 0 0Z",fg,extra=f'transform="rotate({a})"') for a in(-58,0,58)),f"translate({f(x+(i+0.5)*s)} {f(m+(-1)**i*-h*0.02)}) scale(1 {(-1)**i*-1}) scale(0.86)") for i in range(n)))
    if k==4: n=round(w/h); s=w/n; return R("".join(circle(x+(i+0.5)*s,m,h*0.36,"none",1,f'stroke="{fg}" stroke-width="2.2"')+circle(x+(i+0.5)*s,m,h*0.13,fg) for i in range(n)))
    if k==5: return coinband(x,y,w,h,c,fg)
    if k==6: n=round(w/42); s=w/n; q=h*0.34; return R("".join(line(f"M{f(x+(i+0.5)*s-s*0.3)} {f(m)}L{f(x+(i+0.5)*s-s*0.15)} {f(m-q)}H{f(x+(i+0.5)*s+s*0.15)}L{f(x+(i+0.5)*s+s*0.3)} {f(m)}L{f(x+(i+0.5)*s+s*0.15)} {f(m+q)}H{f(x+(i+0.5)*s-s*0.15)}ZM{f(x+(i+0.5)*s+s*0.3)} {f(m)}h{f(s*0.4)}",2.4,fg)+circle(x+(i+0.5)*s,m,3.4,fg) for i in range(-1,n+1)))
    n=round(w/54); s=w/n; return R("".join("".join(circle(x+(i+0.5*(j%2))*s,y+h+4-j*0,s*0.5-r*7,"none",1,f'stroke="{fg}" stroke-width="2.4"') for r in range(3)) for j in(0,1) for i in range(n+1)))
NUM="一二三四五六七八"
PARTS=[  # key, part zh, part en, dates, plate title zh/en, place zh/en, quote, source zh, source en, translation, fn, accent
("antiquity","上古三代","High antiquity: Shang and Zhou","c. 1600–771 BCE","分封","The king grants land","宗廟庭前","before the ancestral hall","溥天之下，莫非王土。率土之濱，莫非王臣。","《詩經・北山》","Book of Songs, “Beishan”","Under the wide sky, no land that is not the king’s; to the edges of the land, no one who is not his subject.",g_zhou,BRZD),
("spring-autumn-warring-states","春秋戰國","Spring and Autumn, Warring States","770–221 BCE","杏壇","Teaching leaves the court","城外樹下","under an apricot tree","有教無類。","《論語・衛靈公》","Analects 15","Where there is teaching, there are no classes of people.",g_school,OCHD),
("qin-han","秦漢","Qin and Han","221 BCE–220 CE","石經","The stone classics","洛陽太學","Imperial Academy, Luoyang","自此以來，則公卿大夫士吏斌斌多文學之士矣","《史記・儒林列傳》","Records of the Grand Historian, ch. 121","From this time on, ministers, grandees and officials were in good number men of learning.",g_han,CIND),
("six-dynasties","魏晉南北朝","Wei, Jin and the Northern and Southern Dynasties","220–589","新亭","At the New Pavilion","建康江邊","by the Yangzi near Jiankang","風景不殊，正自有山河之異！","《世說新語・言語》","A New Account of the Tales of the World, ch. 2","The scenery is no different; it is only that the hills and rivers have changed.",g_jin,"#5b567c"),
("sui-tang","隋唐五代","Sui, Tang and the Five Dynasties","581–960","放榜","The list goes up","長安春日","spring in Chang’an","春風得意馬蹄疾，一日看盡長安花","孟郊〈登科後〉","Meng Jiao, “After Passing the Examination” (796)","Pleased with the spring wind, the horse’s hooves run fast; in one day I see all the flowers of Chang’an.",g_tang,CIN),
("song","兩宋","Northern and Southern Song","960–1279","先憂","First to worry","山寺夜讀","night reading in a hill temple","先天下之憂而憂，後天下之樂而樂乎","范仲淹《岳陽樓記》","Fan Zhongyan, “Yueyang Tower” (1046)","Be first in the world to worry over its worries, and last to enjoy its joys.",g_song,AZD),
("yuan-ming","元明","Yuan and Ming","1271–1644","講學","Open lectures","運河邊的書院","an academy beside the canal","天子之所是未必是，天子之所非未必非","黃宗羲《明夷待訪錄》","Huang Zongxi, Waiting for the Dawn (1660s)","What the Son of Heaven holds right is not always right; what he holds wrong is not always wrong.",g_ming,MALD),
("qing","清代","Qing","1644–1912","海通","The sea lanes open","通商口岸","a treaty port","保天下者，匹夫之賤，與有責焉耳矣","顧炎武《日知錄》","Gu Yanwu, Record of Daily Knowledge (17th century)","Keeping the world whole is a duty in which even the humblest man has a share.",g_qing,"#35506e")]
def slipfor(i): p=PARTS[i]; return slip(p[8],re.sub("[〈〉]","",re.sub(r"^(范仲淹|黃宗羲|顧炎武)","",p[9])) if i!=4 else "孟郊・登科後")
def dial(x,y,r,c,i): # which of the eight parts is this?
    b=circle(x,y,r,PAPER,1,f'stroke="{INK}" stroke-width="4"')
    for k in range(8): a0,a1=math.radians(k*45-90+3),math.radians(k*45-45-3); q=r-7; P=lambda R,a: f"{f(x+R*math.cos(a))} {f(y+R*math.sin(a))}"; b+=path(f"M{P(q*0.46,a0)}L{P(q,a0)}A{q} {q} 0 0 1 {P(q,a1)}L{P(q*0.46,a1)}A{f(q*0.46)} {f(q*0.46)} 0 0 0 {P(q*0.46,a0)}Z",c if k<=i else "#e3d3ac",INK,1.8)
    return b
def plate8(i,body=None,quote=True):
    k,pz,pe,dt,t,te,wz,we,*_,fn,ac=PARTS[i]; b=rect(0,0,1200,1200,PAPER)+speckle(1200,1200,i*7+31,170,["#8a6b3c","#5d4527"],(0.8,2.6),(0.06,0.24))+line("M24 24H1176V1176H24Z",5)+line("M36 36H1164V1164H36Z",2)
    b+=g(clip(f"M0 0H{W0}V{H0}H0Z",(body or fn())+(slipfor(i) if quote else "")),"translate(60 60)")+line(f"M60 60H{60+W0}V{60+H0}H60Z",6)+band_(i,60,948,1080,30,ac)+line("M60 948H1140V978H60Z",3.5)
    return b+seal(122,1072,1.06,NUM[i])+text(t,"ming",74,600,1062,INK,0.12,maxw=640)+text(f"{te}  ·  {we}","felli",34,600,1112,ac,0.01,maxw=780)+text(f"第{NUM[i]}編　{pz}","mingr",26,600,1150,INK,0.08,maxw=700)+dial(1078,1072,46,ac,i)
