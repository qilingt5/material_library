"""Twelve plates: one day in twelve double hours, each hour in another place, with a line from an old book.
Clothing follows late Ming pictures (about 1600); the buildings are regional types known from surviving Ming and Qing examples."""
import re
from china_things import *
from china_art import put_,kid,o_
from detective_kit import sky,fogbank,stars,hills,moon,water,em
W0,H0=1080,872
def rnd(s): return random.Random(s)
def beam(d,w=34,c=WD): return path(d,stroke=INK,w=w+6.4)+path(d,stroke=c,w=w)+path(d,stroke=mix(c,"#ffffff",0.25),w=w*0.2,op=0.7)          # poles and timbers at plate scale
def slip(q,src,x=1056,y=26,sz=25):                                                                              # the old text, in columns read from the right, then its source in small type
    P=[p for p in re.split(r"(?<=[，。；、])",q) if p]; C=[""]
    for p in P:
        if C[-1] and len(C[-1])+len(p)>10: C.append("")
        C[-1]+=p
    C=[c.rstrip("，。；、") if len(c)>1 else c for c in C]; out=[]
    for c in C: out+=[c] if len(c)<=12 else [c[:(len(c)+1)//2],c[(len(c)+1)//2:]]
    s2=re.sub("[《》]","",src).split("・"); s2="・".join(s2[:1]+s2[-1:]) if len(s2)>1 else s2[0]; n=len(out); cw=sz*1.42; w=n*cw+sz*1.1+22; h=max(max(len(c) for c in out)*sz*1.12,len(s2)*sz*0.72*1.12+30)+30; X=x-w
    b=shp(rr(X,y,w,h,2),PAPER,4)+line(rr(X+6,y+6,w-12,h-12,1),1.6,CIND)
    for k,c in enumerate(out): b+=vtext(c,"kai",sz,x-13-cw*(k+0.5),y+15,INK)
    return b+vtext(s2,"kai",sz*0.72,X+12+sz*0.5,y+h-16-len(s2)*sz*0.72*1.12,CIND)
def stool(x,y,s=1,c=WD): return g(shp("M-26 -46L-32 0H-24L-18 -46ZM26 -46L32 0H24L18 -46Z",mix(c,INK,0.2),3.4)+shp(rr(-36,-58,72,13,3),c,3.6),f"translate({f(x)} {f(y)}) scale({f2(s)})")
def bench(x,y,w,s=1,c=WD): return g(shp(f"M{-w/2+16} -46L{-w/2+4} 0H{-w/2+14}L{-w/2+28} -46ZM{w/2-16} -46L{w/2-4} 0H{w/2-14}L{w/2-28} -46Z",mix(c,INK,0.2),3.4)+shp(rr(-w/2,-58,w,13,3),c,3.6),f"translate({f(x)} {f(y)}) scale({f2(s)})")
def tbl(x,y,w,h,c=WD): return "".join(shp(rr(x+q,y-h+14,13,h-14,2),mix(c,INK,0.18),3.6) for q in(12,w-25))+shp(f"M{x+20} {y-h+16}H{x+w-20}V{y-h+30}C{x+w-50} {y-h+30} {x+w-50} {y-h+44} {x+w-70} {y-h+44}H{x+70}C{x+50} {y-h+44} {x+50} {y-h+30} {x+20} {y-h+30}Z",mix(c,INK,0.1),3.4)+shp(rr(x,y-h,w,18,3),c,4)
def jar(x,y,s=1,c="#6b4a34",lid=False,body=""): return g(shp("M-30 0C-52 -24 -58 -66 -34 -88H34C58 -66 52 -24 30 0Z",c,3.6)+shp(rr(-38,-98,76,14,4),mix(c,"#ffffff",0.2),3.4)+path("M-36 -62C-40 -44 -36 -26 -28 -14",stroke=mix(c,"#ffffff",0.5),w=4,op=0.6)+(shp("M-32 -98C-26 -116 26 -116 32 -98Z",CIN,3.4) if lid else "")+body,f"translate({f(x)} {f(y)}) scale({f2(s)})")
def steam(x,y,s=1,op=0.75,n=3,c=SH): return "".join(smoke_(x+(i-(n-1)/2)*34*s,y-(i%2)*16*s,0.62*s,c,op*(1-0.18*(i%2)),15) for i in range(n))
def paving(w,y0,y1,c,ln,seed=1,vx=None): 
    r=rnd(seed); vx=vx if vx is not None else w/2; b=rect(-10,y0,w+20,y1-y0,c); Y=[y0+(y1-y0)*(i/6)**1.5 for i in range(7)]
    b+="".join(line(f"M-10 {f(q)}H{w+10}",2,ln,0.6) for q in Y[1:]); 
    for a,q in zip(Y,Y[1:]):
        for i in range(-14,15): x=vx+(i+r.uniform(-0.2,0.2)+(0.5 if Y.index(a)%2 else 0))*w/11*(0.6+0.9*(a-y0)/(y1-y0)); b+=line(f"M{f(x)} {f(a)}L{f(x+(x-vx)*0.16*(q-a)/(y1-y0)*2)} {f(q)}",2,ln,0.6)
    return b
def pool(x,y,r,c="#ffce7a",op=0.7): return glow(x,y,r,c,op)
def banner(x,y,w,h,s,c=CIN,fg=SH,pole_=True): return (line(f"M{x-w/2-8} {y}H{x+w/2+8}",7,INK)+line(f"M{x-w/2-8} {y}H{x+w/2+8}",3,WDL) if pole_ else "")+shp(f"M{f(x-w/2)} {y}H{f(x+w/2)}V{f(y+h)}L{f(x)} {f(y+h-w*0.26)}L{f(x-w/2)} {f(y+h)}Z",c,3.6)+vtext(s,"ming",min(w*0.66,(h-w*0.3)/len(s)/1.16),x,y+10,fg)
def signb(x,y,w,h,s,c=LACB,fg=GAM): return shp(rr(x-w/2,y,w,h,3),c,4)+line(rr(x-w/2+5,y+5,w-10,h-10,2),1.8,fg)+text("".join(reversed(s)),"ming",min(h*0.66,w/len(s)*0.8),x,y+h*0.74,fg,0.08)         # signs read from the right
def col_(x,y0,y1,w=22,c=CIND,base=True): return shp(rr(x-w/2,y0,w,y1-y0,1),c,4)+line(f"M{x-w*0.22} {y0+4}V{y1-6}",2.4,mix(c,"#ffffff",0.4),0.6)+(shp(f"M{x-w*0.9} {y1}C{x-w*1.1} {y1-w*0.5} {x-w*0.8} {y1-w*0.7} {x-w*0.6} {y1-w*0.7}H{x+w*0.6}C{x+w*0.8} {y1-w*0.7} {x+w*1.1} {y1-w*0.5} {x+w*0.9} {y1}Z","#b3b8b0",3.6) if base else "")
def shop(x,y,w,h,rh=70,c=TIL,wall="#d9c7a1",night=False,two=True,body="",win="grid",wc="#ffd98a",wood_=WD):
    b=rect(x,y-h,w,h,wall)+path(f"M{x} {y-h}V{y}H{x+w}V{y-h}","none",INK,4)
    if two: b+=roof(x,y-h,w,rh,14,22,8,c)+"".join(lattice(x+w*(0.08+i*0.31),y-h+16,w*0.24,h*0.24,win,wood_,wc,4,7,cell=w*0.05,seed=i) for i in range(3))+roof(x,y-h*0.56,w,rh*0.5,4,26,4,c,ridge=9)
    else: b+=roof(x,y-h,w,rh,14,24,8,c)
    return b+body
# =============== the plates ===============
def p_zi():
    S_=[(0,"#0c1526",1),(0.6,"#1f3352",1),(1,"#3f5570",1)]; b=sky(W0,560,S_)+stars(W0,300,70,3)+moon(520,96,42,"#f3ead0",0.5)+path(hills(W0,330,20,3),"#16243a",INK,2)
    nt=lambda c: mix(c,"#14233c",0.52)
    b+=shop(-60,560,330,360,64,nt(TIL),nt("#d9c7a1"),wood_="#2b1f22",wc="#e8b765")+shop(300,560,360,330,60,nt(TIL),nt("#c9beab"),wood_="#2b1f22",wc="#f0c678")+shop(700,560,420,380,70,nt(TIL),nt("#d9c7a1"),wood_="#2b1f22",wc="#e2ac5c")
    b+=rect(330,440,300,120,"#f3c878")+"".join(line(f"M{330+i*50} 440V560",5,"#3a2620") for i in range(7))+line("M330 440H630V560H330Z",7,"#3a2620")+put_(430,566,150,top="#5a3b34",bottom=IND,head="cloth",hc=AZD,h1=(14,-60),h2=(12,-56))+put_(540,566,150,flip=True,garb="robe",top="#4c3a44",trim=SH,head="topknot",wide=True)
    b+=door(40,420,120,140,"#4b2524",frame="#2b1f22")+door(850,410,140,150,"#4b2524",frame="#2b1f22")+paving(W0,556,H0,"#2c3a50","#152032",5)
    b+=pool(300,560,430,"#ffb95a",0.75)+pool(300,760,360,"#ffb95a",0.4)+"".join(lantern(x,y,s,CIN,True,c) for x,y,s,c in((90,300,0.62,""),(214,352,0.5,""),(690,330,0.62,""),(1010,300,0.7,"")))
    b+=beam("M120 470C200 440 360 440 450 470",12,WDL)+line("M150 466V560M424 466V560",4)+wood(92,560,120,130,WD,2,4)+wood(100,540,104,24,WDD,0,4)+jar(152,540,0.52,"#8f8a74")+shp("M364 690V590H490V690Z","#9c5a3c",4)+shp("M356 590H498V572H356Z",IRON,4)+shp("M382 572C384 548 470 548 472 572Z","#c7ccc6",4)+shp("M392 690V640A34 34 0 0 1 460 640V690Z","#1d1716",4)+path("M404 688C400 656 420 650 426 630C436 650 452 656 448 688Z","#f08a2e")+steam(426,556,1.15,0.8)+lantern(300,392,0.8,"#e3b062",True,"麵")
    b+=put_(268,744,268,top=OCH,bottom=IND,head="cloth",hc=SH,h1=(26,-56),h2=(20,-48),p1=(6,0),p2=(-8,0),apron=SH,sash=OCHD,front=line("M24 -56L44 -66",1.8,WDL)+o_("M42 -70C44 -60 56 -60 58 -70Z",IRON,0.8))
    b+=tbl(520,808,190,86)+em(blue_white(),580,704,0.056)+em(blue_white(),660,704,0.056)+steam(580,690,0.4,0.6,1)+bench(566,836,150)+put_(560,836,250,top=AZ,bottom=HEMP,head="topknot",seat=True,hip=(-4,-31),p1=(20,0),p2=(14,0),h1=(24,-60),h2=(22,-54),front=line("M24 -61L34 -72M26 -60L37 -70",0.9,WDL))
    b+=put_(890,812,300,flip=True,top="#4d6b63",bottom="#8f8a74",head="hat",hc="#b89a50",h1=(24,-50),h2=(16,-66),p1=(12,0),p2=(-14,0),sash=CIND,back=line("M16 -66L34 -78",2,WDL)+o_("M6 -74L22 -80L25 -70L9 -64Z",GAM,0.8)+line("M12 -71L20 -74",1.4),front=line("M24 -50V-40",1)+g(lantern(0,0,0.3,"#e3b062",True,"更"),"translate(24 -36)"))+g(dog("#6b5b4a"),"translate(1010 838) scale(-1.1 1.1)")
    return b
def p_chou():
    b=rect(0,0,W0,H0,"#5a4030")+"".join(line(f"M0 {y}H{W0}",3,"#3a271e",0.5) for y in range(60,600,66))+speckle(W0,600,4,200,["#2a1b15","#8a6a4c"],(1,3),(0.1,0.35))+beam("M-20 60H1100",34,"#4a3226")+beam("M180 40V620M900 40V620",30,"#4a3226")
    b+=rect(30,120,130,190,"#16243a")+circle(110,170,24,"#f3ead0")+"".join(line(f"M{30+i*26} 120V310",6,INK) for i in range(6))+line("M30 120H160V310H30Z",10)+g(rooster(),"translate(74 322) scale(1.4)")+rect(-10,590,W0+20,300,"#7a5a42")+"".join(line(f"M-10 {y}H{W0+10}",2.4,"#4a3226",0.6) for y in(640,710,800))
    b+=pool(470,250,620,"#ffb95a",0.72)+pool(470,250,240,"#ffd98a",0.8)+line("M470 60V210",4)+shp("M430 210H510L498 236H442Z",BRO,4)+flame(486,212,0.36)
    b+=shp("M700 610V470H1060V610Z","#a08a70",5)+brick(704,474,352,134,44,22,"#a89378",4,2,0.5)+shp(rr(690,448,384,28,3),"#c9bda6",5)+shp("M760 450C770 400 960 400 970 450Z",IRON,5)+shp(ell(865,412,104,18),"#efe9d8",4)+shp("M820 610V552A44 40 0 0 1 908 552V610Z","#1d1716",5)+path("M838 608C832 566 858 560 864 534C876 560 898 570 892 608Z","#f08a2e")+path("M852 608C850 584 862 580 866 562C876 582 882 590 878 608Z","#ffe08a")+steam(866,392,1.7,0.75,4)
    b+=put_(1000,800,360,flip=True,garb="dress",top=MAL,bottom="#8c6a4a",trim=SH,head="scarf",hc=AZ,h1=(28,-70),h2=(24,-62),apron=SH,front=line("M28 -70L40 -90",2.2,WDL)+o_("M34 -94a7 5 0 1 0 14 0Z","#c7ccc6",0.8))
    mill=lambda: shp("M-170 40H170L150 90H-150Z","#8f958f",5)+shp(ell(0,40,170,38),"#b4b9b1",5)+path("M-150 46Q0 92 150 46",stroke="#f3eee0",w=12)+shp("M-112 -44H112V22C80 44 -80 44 -112 22Z","#9da39c",5)+shp(ell(0,-44,112,27),"#c0c4bc",5)+shp(ell(36,-46,18,8),"#23262a",3)+"".join(circle(26+i*6,-52+(i%3)*4,4,GAM,1,f'stroke="{INK}" stroke-width="1.4"') for i in range(5))+"".join(line(f"M{-90+i*22} {4+abs(4-i)*-1.5:.0f}l7 26",2.4,INK,0.4) for i in range(9))+"".join(shp(rr(x,86,30,86,2),WD,4) for x in(-130,100))
    b+=g(mill(),"translate(560 610)")+shp("M676 700L760 700L748 800H690Z","#a9744a",4)+shp(ell(718,700,42,12),"#f3eee0",4)+path("M706 662C716 670 718 684 716 698",stroke="#f3eee0",w=10)
    b+=line("M330 76V518",3.4)+beam("M190 520H360M276 520L460 578",15,WDL)
    b+=put_(196,806,410,top=OCH,bottom=IND,head="cloth",hc=CIND,h1=(24,-68),h2=(22,-70),p1=(14,0),p2=(-20,0),lean=16,hip=(-6,-48),sash=SH,roll=True)
    b+=jar(80,846,1.15,"#6b4a34")+jar(330,856,0.9,"#8f8a74",True)+wood(420,790,230,22,WDL,0,4)+"".join(shp(rr(436+i*52,756,46,34,3),WH,3.4) for i in range(4))+"".join(shp(rr(462+i*52,722,46,34,3),WH,3.4) for i in range(3))+legs([(436,812,14,50),(620,812,14,50)],WD,4)
    return b
def p_yin():
    b=sky(W0,520,[(0,"#22365a",1),(0.55,"#7d7a9a",1),(0.85,"#e8a88a",1),(1,"#f6d3a4",1)])+stars(W0,180,24,6)+g(moon(0,0,28,"#f3ead0",0.3),"translate(150 110)")+roof(560,390,480,96,30,40,14,mix(TIL,"#54506e",0.4))+rect(560,390,480,120,"#8d8794")
    b+=bare(300,470,470,7,"#4b3c42",5,30,4)+bare(966,440,330,9,"#4b3c42",5,20,-6)
    wall=mix(BRK,"#6d6a86",0.25); b+=brick(-10,470,1100,200,46,18,wall,3,1.6,0.45)+roof(-20,474,560,34,2,20,2,TIL,ridge=12)+roof(850,474,260,34,2,20,2,TIL,ridge=12)
    b+=brick(520,400,330,272,40,17,mix(wall,"#ffffff",0.08),6,1.6,0.5)+path("M520 400H850V672H520Z","none",INK,4)+roof(520,400,330,86,20,32,10,TIL,ends="kick")+door(598,446,174,212,CIND,True,WDD,0.42,"#f0b765",True)+signb(685,410,130,34,"平安")+couplet(552,456,34,170,"福滿人間")+couplet(784,456,34,170,"春歸大地")
    b+="".join(g(shp("M-26 0V-20H26V0Z",BRKL,4)+dot_(0,-42,25,"#c3c6bd",4)+circle(0,-42,14,"none",1,f'stroke="{INK}" stroke-width="2.4"'),f"translate({x} 690)") for x in(560,810))+shp("M560 690H810L826 716H544Z","#b9b9b4",4)
    b+=rect(-10,668,W0+20,220,"#a39ca3")+"".join(line(f"M{x} {y}h{l}",3,"#6b6673",0.5) for x,y,l in((40,730,120),(300,760,160),(700,770,140),(900,740,120),(120,820,200),(560,836,180)))+shp("M560 690H810L826 716H544Z","#b9b9b4",4)
    b+=put_(690,700,230,garb="dress",top=CIN,bottom=AZD,trim=SH,head="bun",h1=(18,-52),h2=(12,-54),front=line("M18 -52V-42",1)+g(lantern(0,0,0.26,"#e3b062",True),"translate(18 -38)"))
    b+=put_(330,820,440,garb="monk",top="#b9a88c",hc=OCH,head="bald",wide=True,h1=(24,-66),h2=(22,-54),p1=(10,0),p2=(-12,0),back=o_("M20 -58C20 -66 34 -68 38 -60C42 -52 36 -46 28 -47C22 -48 19 -52 20 -58Z","#a9683d",0.9)+line("M29 -53H37",1.6),front=line("M24 -67L38 -68",1.6,WDL)+circle(39,-68,2.6,OCHD,1,f'stroke="{INK}" stroke-width="0.7"')+"".join(path(f"M{44+i*4} {-70-i*3}q4 5 1 11",stroke=INK,w=0.8,op=0.7-i*0.2) for i in range(3)))
    b+=put_(960,812,300,flip=True,top=AZ,bottom=HEMP,head="cloth",hc=OCHD,h1=(20,-46),h2=(14,-60),lean=10,p1=(8,0),p2=(-8,0),back=line("M10 -70L34 -10",3,INK)+line("M10 -70L34 -10",1.5,WDL)+o_("M30 -14L20 0H48L38 -13Z",STRAW,0.9))
    return b
def terrace(y,amp,seed,c1,c2,grass="#7fa15a",h=44):
    r=rnd(seed); P=[(-20+i*115,y+amp*math.sin(i*0.9+seed)+r.uniform(-6,6)) for i in range(11)]; top=smooth(P,False,1.0); u,d=lin([(0,c1,1),(1,c2,1)]); return d+path(top+f"L{W0+60} {H0+40}L-60 {H0+40}Z",u,INK,3)+path(top,stroke=INK,w=13)+path(top,stroke=grass,w=8)
def stilt(x,y,s,c=WD):
    b="".join(shp(rr(q,-70,12,72+(q%40)*0.3,1),mix(c,INK,0.2),3.4) for q in(-96,-50,0,44,88))+line("M-96 -30L-40 -66M88 -30L44 -66",6)+shp("M-116 -72H116V-84H-116Z",mix(c,INK,0.1),3.6)+shp("M-100 -84H104V-170H-100Z",c,4)+"".join(line(f"M{-100+i*17} -84V-170",1.8,INK,0.4) for i in range(12))+rect(-116,-108,232,3,INK)+"".join(line(f"M{-112+i*16} -84V-108",3,INK) for i in range(15))+lattice(-70,-156,44,36,"grid",WDD,"#f0dfae",3,5,cell=12)+lattice(30,-156,44,36,"grid",WDD,"#f0dfae",3,5,cell=12)+shp(rr(-14,-158,30,74,1),WDD,3)+roof(-104,-170,210,64,26,26,14,"#5a5450",ridge=10,ends="kick"); return g(b,f"translate({x} {y}) scale({s})")
def p_mao():
    b=sky(W0,520,[(0,"#f0b48a",1),(0.4,"#f7d3a0",1),(1,"#fbeccb",1)])+glow(640,300,420,"#fff2c4",0.9)+circle(640,250,58,CIN,1,f'stroke="{INK}" stroke-width="3"')+path(hills(W0,300,60,5),"#9db3a4",INK,2.4)+fogbank(W0,330,90,"#fff6e2",0.8,3)+path(hills(W0,372,46,11),"#6f9484",INK,2.6)+fogbank(W0,410,70,"#fff6e2",0.7,8)
    b+=cloud(230,150,0.6,"#fdf0d6",INK,2.4)+cloud(930,120,0.5,"#fdf0d6",INK,2.4)+"".join(bird(x,y,s,INK,2.6) for x,y,s in((420,190,1),(470,170,0.8),(520,206,0.7)))
    for i,(y,a) in enumerate(((430,16),(476,20),(526,16),(580,20),(640,14))): b+=terrace(y,a,i*3+2,mix("#f5cfa0",AZL,i*0.14),mix("#c9d6c4",AZL,0.3+i*0.12))+("".join(rice(60+k*46,y+34+(k*7%11),0.6,"#8fae5d",k) for k in range(23) if (k+i)%3) if i in(1,2,3) else "")
    b+=stilt(196,556,0.92)+stilt(330,520,0.6)+leafy(60,560,170,4,MAL)+bamboo(400,540,150,3,2,gap=14,w=6)+smoke_(214,374,0.7,SH,0.8)
    b+=water(W0,700,190,6,["#fff3d6","#7fa6bd","#4d6f92"],60)
    b+="".join(oval(x,y,a,9,"#e8d5b0",0.5) for x,y,a in((760,826,150),(390,836,60)))+g(buffalo("#5c6063"),"translate(760 822) scale(3.5)")+path("M590 740C560 720 530 700 470 706",stroke=INK,w=5)+line("M856 646C780 620 700 640 560 730",3.4,INK)+em(g(curved_plough(),"translate(1000 0) scale(-1 1)"),462,730,0.3)
    b+=put_(326,838,380,top=OCH,bottom=IND,head="hat",roll=True,bare=True,h1=(20,-62),h2=(24,-60),lean=12,p1=(16,0),p2=(-14,0),sash=SH,back="")+path("M300 836q40 -14 90 0",stroke="#fff3d6",w=6)+line("M400 604C500 480 620 480 720 600",2.6)+g(duck(SH),"translate(980 846) scale(1.1)")+g(duck("#c9b38f","#3b6a58"),"translate(910 856) scale(0.9)")
    return b
def p_chen():
    b=rect(0,0,W0,H0,"#eadfc6")+speckle(W0,600,8,120,["#b9a98a","#8a7a62"],(1,3),(0.1,0.3))+"".join(beam(f"M{x} -20L{x} 74",20,WDD) for x in range(60,1100,130))+beam("M-20 84H1100",28,WD)
    b+=rect(-10,640,W0+20,240,"#b8aa92")+"".join(line(f"M-10 {y}H{W0+10}",2.4,"#8a7d68",0.7) for y in(690,760,850))+"".join(line(f"M{x} 640L{x+(x-540)*0.36:.0f} 880",2.4,"#8a7d68",0.6) for x in range(0,1100,110))
    b+=lattice(70,170,190,190,"step",WDD,"#fdf6da",7,12)+"".join((lambda u,d: d+poly([(80,180),(250,180),(620,800),(300,800)],u))(*lin([(0,"#fff3c4",0.6),(1,"#fff3c4",0)])) for _ in(0,))
    b+=shp("M470 650V410H930V650Z",SH,5)+shp(rr(452,384,500,32,3),"#c9bda6",5)+path("M486 430H914V632H486Z","none",AZ,4)+sprig(560,470,0.8,AZ)+sprig(840,470,0.8,AZ,180)+sprig(700,466,0.8,CIN)+"".join(shp(f"M{x-46} 650V580A46 44 0 0 1 {x+46} 580V650Z","#1d1716",5)+path(f"M{x-28} 648C{x-34} 604 {x-6} 596 {x} 568C{x+12} 598 {x+34} 606 {x+28} 648Z","#f08a2e")+path(f"M{x-12} 648C{x-14} 622 {x} 616 {x+2} 600C{x+12} 620 {x+16} 628 {x+12} 648Z","#ffe08a") for x in(590,800))
    b+=shp("M640 384V130H900V384Z",SH,5)+shp(rr(626,112,288,26,3),"#c9bda6",5)+shp(rr(700,170,140,150,2),WDD,5)+rect(712,182,116,126,CIN)+shp("M690 170H850L830 142H710Z",TIL,4)+text("灶君","ming",46,770,262,INK)+"".join(line(f"M{x} 336V318",4,CIN)+circle(x,314,4,GAM) for x in(744,770,796))+shp(rr(730,336,80,14,3),BRASS,3.4)
    b+=em(steamer(),570,300,0.23)+shp("M720 384C724 346 870 346 874 384Z",IRON,5)+shp("M716 380H880L872 362H724Z",WDL,4)+steam(566,238,1.5,0.9,4,WH)
    b+=put_(398,792,430,garb="dress",top=AZ,bottom="#b9683f",trim=SH,head="bun",h1=(29,-86),h2=(22,-60),apron=SH,p1=(8,0),p2=(-6,0),front=g(o_("M-15 0C-14 -10 14 -10 15 0Z","#dfbf7e",0.9)+circle(0,-9,1.8,OCHD),"translate(36 -92) rotate(-18)"))
    b+=stool(960,806,0.8)+kid(964,806,250,flip=True,top=CIN,bottom=MAL,seat=True,hip=(-2,-26),p1=(18,0),p2=(12,0),h1=(28,-34),h2=(26,-30),head="tufts",front=line("M26 -32L58 -22",2.4,WDL))+"".join(line(f"M{850+i*12} {830+(i%3)*8}l90 -14",9,INK)+line(f"M{850+i*12} {830+(i%3)*8}l90 -14",5,WDL) for i in range(5))
    b+=tbl(60,812,250,120)+em(blue_white(),120,672,0.07)+em(blue_white(),190,672,0.07)+em(blue_white(),260,672,0.07)+steam(190,652,0.4,0.6,1)+line("M300 96V150M350 96V140",4)+g(fish_("#a3673f"),"translate(300 200) rotate(90) scale(1.6)")+g(fish_("#a3673f"),"translate(352 186) rotate(90) scale(1.4)")+jar(1024,650,1.05,"#6b4a34")
    return b
def cave(x,y,w,h,c="#d9a566",door_="#7a4a30",cut=True,n=1):
    R=w/2; a=f"M{x-R} {y}V{y-h+R}A{R} {R} 0 0 1 {x+R} {y-h+R}V{y}Z"; r2=R*0.88; q=f"M{x-r2} {y}V{y-h+R}A{r2} {r2} 0 0 1 {x+r2} {y-h+R}V{y}Z"; b=shp(a,"#c9beab",5)+"".join(line(f"M{f(x+R*math.cos(t))} {f(y-h+R-R*math.sin(t))}L{f(x+r2*math.cos(t))} {f(y-h+R-r2*math.sin(t))}",2.4) for t in [i*math.pi/12 for i in range(13)])+shp(q,"#f6e8c2",4)
    k=y-h+R; b+=clip(q,"".join(line(f"M{x-r2} {f(k-i*20)}H{x+r2}",4,WDD) for i in range(1,8))+"".join(line(f"M{f(x-r2+i*22)} {y-h}V{k}",4,WDD) for i in range(1,int(2*r2/22)+1)))+shp(rr(x-r2,k-5,2*r2,12,1),WDD,3.4)
    dw=w*0.3; b+=shp(rr(x+r2-dw-6,k+7,dw,y-k-7,1),door_,4)+line(f"M{f(x+r2-dw/2-6)} {k+10}V{y-4}",2.4)+lattice(x-r2+12,k+18,2*r2-dw-34,(y-k)*0.46,"grid",WDD,"#f6e8c2",3.4,6,cell=20)+shp(rr(x-r2,k+(y-k)*0.62,2*r2-dw-8,(y-k)*0.38,1),"#c79a63",4)
    if cut: b+=em(papercut(),x-r2+12+(2*r2-dw-34)*0.5,k+18+(y-k)*0.23,(y-k)*0.00036)
    return b
def p_si():
    b=sky(W0,300,[(0,"#8fbccb",1),(1,"#e9e6cf",1)])+path("M-20 260C80 150 180 190 260 120C380 60 460 150 560 110C700 50 820 140 920 90C1000 70 1060 120 1110 110V900H-20Z","#d9a566",INK,4)+"".join(path(f"M{x} {y}C{x+8} {y+70} {x-10} {y+120} {x+4} {y+200}",stroke=OCHD,w=3,op=0.5) for x,y in((90,220),(200,180),(330,130),(520,150),(700,120),(860,140),(980,130)))+"".join(path(f"M{x} {y}q50 -12 100 4",stroke=OCHD,w=3,op=0.4) for x,y in((60,300),(280,220),(600,190),(840,220)))+"".join(blob(x,y,28,15,"#8fae5d",i,2.4,8) for i,(x,y) in enumerate(((240,122),(300,104),(700,82),(770,84),(1020,96))))
    b+=shp("M-20 270C300 246 760 252 1110 268V640H-20Z","#e0b070",5)+line("M-20 300C300 278 760 282 1110 298",7,OCHD,0.6)+cave(190,640,250,300)+cave(500,640,250,300)+cave(810,640,250,300)
    b+="".join(rope(f"M{x} 340V{560}",7,STRAW)+"".join(g(shp("M0 0C12 6 15 34 0 46C-15 34 -12 6 0 0Z",c,3),f"translate({x} {346+i*22}) rotate({s*50})") for i in range(9) for s in(-1,1)) for x,c in((346,GAM),(656,CIN)))
    b+=rect(-10,640,W0+20,240,"#e3bd84")+"".join(line(f"M{x} {y}q30 -8 60 0",3,OCHD,0.4) for x,y in((60,700),(320,690),(560,720),(820,690),(940,770),(120,820),(460,850)))
    b+=leafy(1010,680,430,6,"#7f9a4c","#6a4e3a",8)+"".join(circle(x,y,6,CIN,1,f'stroke="{INK}" stroke-width="2"') for x,y in((900,330),(940,360),(980,300),(1030,350),(1060,310),(960,410)))
    b+=em(spinwheel(),470,680,0.4)+stool(700,822,1.0)+put_(708,822,340,flip=True,garb="dress",top=MAL,bottom=AZD,trim=SH,head="scarf",hc=CIN,seat=True,hip=(-4,-34),p1=(20,0),p2=(12,0),h1=(28,-56),h2=(34,-70),elbow=1)
    b+=stool(196,820,0.9)+put_(190,820,320,garb="dress",top="#c98a7a",bottom="#8a7a5a",trim=SH,head="bun",age=2,seat=True,hip=(-2,-32),p1=(20,0),p2=(14,0),h1=(24,-54),h2=(30,-60),front=oval(29,-57,5.6,3.6,WH,1,f'stroke="{INK}" stroke-width="0.9"')+line("M25 -57q4 -3 8 0M25 -55q4 3 8 0",0.5))+em(bamboo_basket(),330,800,0.12)+"".join(circle(306+i*16,786-(i%2)*8,12,WH,1,f'stroke="{INK}" stroke-width="2.6"') for i in range(4))
    b+=g(hen(),"translate(860 806) scale(1.3)")+"".join(g(hen("#f0cf7a"),f"translate({x} {y}) scale(0.55)") for x,y in((910,816),(944,808),(922,840)))
    return b
def p_wu():
    b=sky(W0,300,[(0,"#9cc7cf",1),(1,"#f2ead0",1)])+cloud(180,60,0.55,WH,INK,2.4)
    def front(x,w,s,name,c,bodyf): return shop(x,610,w,440,78,TIL,"#e3cfa4",win="step" if x<300 else "lantern",wc="#f8ecc6")+rect(x+10,396,w-20,214,"#4a352a")+bodyf(x)+col_(x+8,384,612,18,WD,False)+col_(x+w-8,384,612,18,WD,False)+signb(x+w/2,368,w*0.6,44,name)
    cloth=lambda x: "".join(shp(rr(x+24+i*36,414,28,120,2),c,3) for i,c in enumerate((AZ,CIN,GAM,MAL,"#e5b0a0",IND,SH,OCH)))+wood(x+14,556,300,56,WD,1,4)+"".join(shp(rr(x+30+i*56,536,50,20,8),c,3) for i,c in enumerate((AZL,CIN,GAM,MAL,IND)))
    rice_=lambda x: "".join(shp(f"M{x+20+i*76} 540H{x+84+i*76}L{x+90+i*76} 612H{x+14+i*76}Z",WDL,4)+shp(f"M{x+20+i*76} 540Q{x+52+i*76} {498} {x+84+i*76} 540Z",c,3.6) for i,c in enumerate((WH,GAM,"#c9503f",WH)))+"".join(shp(ell(x+60+i*90,440,40,34),HEMP,3.6) for i in range(3))+"".join(shp(ell(x+100+i*90,470,40,34),"#c7b184",3.6) for i in range(2))
    herb=lambda x: "".join(shp(rr(x+18+i*42,404+j*36,38,32,1),WD,2.6)+circle(x+37+i*42,420+j*36,3,BRASS_L) for i in range(7) for j in range(4))+wood(x+14,552,310,60,WDD,1,4)+em(abacus(),x+90,534,0.09)+em(vase(),x+220,520,0.08)+em(vase(),x+270,520,0.08)
    b+=front(-40,344,0,"布莊",0,cloth)+front(330,344,0,"米行",0,rice_)+front(700,400,0,"藥鋪",0,herb)
    b+=put_(1000,606,210,flip=True,garb="robe",top="#6d6a86",trim=SH,head="fang",beard=True,wide=True,h1=(14,-54),h2=(12,-50))+banner(316,250,52,170,"上等白米",CIN)+banner(690,236,52,190,"丸散膏丹",AZD)
    b+=paving(W0,606,H0,"#d9ccb0","#a3967c",3)
    b+=put_(78,790,330,flip=True,garb="dress",top="#d98a78",bottom=MALD,trim=SH,head="bun",h1=(16,-54),h2=(12,-58),wide=True)
    s=1.02; b+=g(em(peddler(),0,0,0.56),"translate(420 690)")+put_(400,828,380,flip=True,top=OCH,bottom=HEMP,head="cloth",hc=IND,h1=(18,-92),h2=(-4,-84),p1=(14,0),p2=(-12,0),sash=CIN,roll=True,smile=1.1)+kid(176,826,226,top=AZ,bottom=OCH,h1=(20,-86),h2=(14,-60))
    b+=put_(760,800,330,top=MAL,bottom=IND,head="hat",h1=(20,-66),h2=(18,-58),apron=HEMP,p1=(6,0),p2=(-8,0),front=line("M12 -60L50 -66",1.6,WDL)+line("M40 -65V-50M14 -60V-52",0.8)+o_("M8 -52H20L18 -46H10Z",IRON,0.7)+g(fish_(AZL),"translate(40 -36) rotate(90) scale(0.42)"))
    b+=shp("M826 800H1040L1020 852H846Z",STRAW,4)+line("M832 818H1034M838 836H1028",3,OCHD,0.6)+"".join(g(fish_((AZL,"#a9b3ad",CIN)[i%3]),f"translate({870+i*38} {792-(i%2)*10}) rotate({-14+i*6}) scale(1)") for i in range(5))
    return b
def p_wei():
    b=rect(0,0,W0,H0,"#eadcc0")+rect(0,0,320,640,"#d5e6e2")+rect(0,-10,W0,40,WDD)
    b+=rect(-10,150,310,490,SH)+roof(-60,176,340,70,6,24,4,TIL,ridge=0.1)+speckle(300,460,3,60,["#a9b3a4"],(2,6),(0.1,0.3))
    u,d=lin([(0,"#fffbe6",0.85),(1,"#fffbe6",0)]); b+=d+poly([(40,176),(270,176),(560,860),(160,860)],u)+banana(120,640,330,3)+rock(214,644,90,90,ln=3.4)+jar(60,690,1.2,"#6d7f86",body=path("M-30 -60C-10 -70 10 -50 32 -62",stroke=WH,w=3,op=0.5))
    b+=beam("M-20 40H1100",40,WD)+"".join(shp(f"M{x-60} 62C{x-30} 62 {x-20} 100 {x-14} 124H{x+14}C{x+20} 100 {x+30} 62 {x+60} 62Z",WD,4)+line(f"M{x-34} 74q20 6 24 34M{x+34} 74q-20 6 -24 34",3,GAM,0.8) for x in(320,1010))+col_(320,60,700,34,"#7a3b2f")+col_(1010,60,680,34,"#7a3b2f")
    b+=rect(-10,656,W0+20,234,"#b7a88e")+"".join(line(f"M-10 {y}H{W0+10}",2.4,"#8a7d68",0.7) for y in(712,790))+"".join(line(f"M{x} 660L{x+(x-600)*0.4:.0f} 880",2.4,"#8a7d68",0.6) for x in range(0,1200,120))
    b+=g(shp(rr(540,110,270,74,3),LACB,5)+line(rr(550,120,250,54,2),2.4,GAM)+text("堂正明","ming",52,675,166,GAM,0.12)+shp(rr(596,206,158,270,2),"#e9d9b4",4)+rect(612,232,126,218,"#f8f0da")+path("M620 420C640 380 660 390 676 350C690 380 712 370 730 420Z",MALL,INK,2.4)+path("M620 440h110",stroke=INK,w=2)+shp(rr(588,470,174,12,4),WDD,3.4)+shp(rr(588,200,174,10,3),WDD,3)+couplet(518,210,46,266,"教不嚴師之惰","#e9d9b4")+couplet(786,210,46,266,"養不教父之過","#e9d9b4"),"translate(-44 0)")
    b+=tbl(490,656,330,122,"#6e4030")+em(desk_set(),570,518,0.1)+shp("M640 526L716 522L722 532L644 538Z",WH,3)+em(vase(),774,494,0.08)
    b+=put_(930,676,400,flip=True,garb="robe",top="#4d6b63",trim=SH,head="fang",beard=True,age=2,wide=True,hip=(-2,-46),h1=(26,-62),h2=(30,-66),p1=(6,0),p2=(-4,0),front=g(shp("M-9 -7L0 -5L9 -7V6L0 8L-9 6Z",WH,0.9)+line("M0 -5V8M-7 -3L-2 -2M-7 0L-2 1M2 -2L7 -3M2 1L7 0",0.5),"translate(32 -70)"))
    def desk(x,y,k,flip=False,**kw): return stool(x-(66 if not flip else -66),y+18,0.86)+kid(x-(70 if not flip else -70),y+18,250,flip,seat=True,hip=(-2,-30),p1=(18,0),p2=(12,0),**kw)+tbl(x-64,y+16,168,86,WD)+(shp(f"M{x-20} {y-76}L{x+40} {y-78}L{x+46} {y-70}L{x-22} {y-68}Z",WH,3) if k else shp(f"M{x-10} {y-90}L{x+16} {y-84}L{x+42} {y-90}V{y-72}L{x+16} {y-66}L{x-10} {y-72}Z",IND,3))
    b+=desk(450,800,1,top=AZ,bottom=OCH,h1=(26,-48),h2=(20,-46),front=line("M27 -46L31 -62",1.6,WDL),tilt=8)+desk(690,824,0,top=CIN,bottom=IND,h1=(22,-54),h2=(26,-56),smile=1.2)+desk(930,816,1,top=GAM,bottom=MAL,h1=(26,-44),h2=(20,-44),lean=16,tilt=26,eyes="shut")
    return b
def gallery(x0,x1,y,h=120,c=WD,n=9):
    w=x1-x0; b=rect(x0,y-h,w,h,"#3e2d25",0,0.35)+"".join(col_(x0+w*i/n,y-h,y,13,c,False) for i in range(n+1))+shp(rr(x0-10,y-42,w+20,9,1),c,3.4)+"".join(line(f"M{f(x0+i*13)} {y-34}V{y}",3.4,c) for i in range(int(w/13)))+shp(rr(x0-14,y,w+28,17,2),mix(c,INK,0.15),4)+"".join(shp(f"M{f(x0-10+i*(w+20)/26)} {y+16}h{f((w+20)/26-3)}v44h{f(-(w+20)/26+3)}Z",mix(c,INK,0.05*(i%3)),2.4) for i in range(26)); return b
def p_shen():
    b=sky(W0,560,[(0,"#a9cdd0",1),(0.7,"#e9edd8",1),(1,"#f7efd6",1)])+path(hills(W0,250,90,4,8),"#9dbdb6",INK,2.4)+fogbank(W0,320,110,WH,0.8,5)+path(hills(W0,350,60,9,7),"#6f9f8c",INK,2.6)+fogbank(W0,410,80,WH,0.6,2)+rect(0,560,W0,320,"#86b0b8")+water(W0,600,280,5,[WH,AZ,AZL],70)
    b+=path("M-20 560C60 520 150 540 210 590C250 640 230 760 200 900H-20Z","#8aa98a",INK,4)+path("M1110 540C1010 520 930 550 880 600C850 660 870 780 900 900H1110Z","#8aa98a",INK,4)+"".join(rock(x,y,w,h_,"#9aa39c",i+1) for i,(x,y,w,h_) in enumerate(((210,700,120,110),(150,800,150,120),(890,710,130,120),(960,820,170,130))))
    b+=beam("M190 640C360 470 720 470 890 640",24,WDD)+"".join(beam(f"M{x} {y}V506",14,WDD) for x,y in((300,570),(420,522),(660,522),(780,570)))+beam("M200 680L420 500M880 680L660 500",18,WDD)
    b+=gallery(110,970,490,150)+roof(110,344,860,70,20,34,10,TIL)+roof(430,280,220,60,22,26,14,TIL,ends="kick",ridge=12)+rect(446,280,188,30,"#6b4a38")+line("M446 280V312H634V280",4)+signb(540,284,92,28,"茶亭")
    b+=put_(300,490,150,flip=False,top=AZ,bottom=HEMP,head="hat",seat=True,hip=(-4,-34),p1=(16,0),p2=(12,0),h1=(16,-60),h2=(14,-56))+put_(420,490,160,garb="dress",top=CIN,bottom=IND,trim=SH,head="bun",h1=(20,-60),h2=(16,-54),apron=SH,front=o_("M18 -64h9l-2 6h-5Z",PORC,0.8))+em(teapot(),500,434,0.05)+wood(476,450,60,40,WD,1,3)+put_(610,490,155,flip=True,top=OCH,bottom=IND,head="cloth",hc=SH,h1=(16,-74),h2=(12,-58),front=o_("M12 -78h9l-2 6h-5Z",PORC,0.8))+put_(752,490,150,flip=True,garb="robe",top=GAM,trim=SH,head="fang",wide=True,beard=True)+"".join(line(f"M{f(110+i*13)} 456V490",3.4,WD) for i in range(int(860/13)))+shp(rr(100,448,880,9,1),WD,3.4)
    b+=g(put_(0,0,270,top=MAL,bottom=HEMP,head="hat",roll=True,h1=(16,-86),h2=(-12,-84),p1=(14,0),p2=(-14,0),sash=OCHD,front=pole(basket(24,20,28,"".join(circle(x,-2,4,c,1,f'stroke="{INK}" stroke-width="0.8"') for x,c in((-7,CIN),(0,GAM),(7,MAL)))),basket(24,20,28,blob(0,-3,11,7,MALL,2,0.9,8)),L=42)),"translate(96 780)")+em(barrow(),985,660,0.24)
    b+=pine(60,560,330,3)+willow(1040,600,360,4)+put_(606,786,180,flip=True,top=IND,bottom=HEMP,head="hat",h1=(16,-70),h2=(18,-50),cape=True)+em(sampan(),540,745,0.27)
    return b
def tulou(x,y,w,h,c="#dcb273",night=0,face="#d8a967"):
    e=w*0.11; q=lambda k: (w/2*k); m=lambda cc: mix(cc,"#1a2236",night); b=shp(f"M{x-w/2} {y-h}V{y-e*0.2}Q{x} {y+e*1.6} {x+w/2} {y-e*0.2}V{y-h}Q{x} {y-h+e*1.7} {x-w/2} {y-h}Z",m(face),4.6)
    b+="".join(path(f"M{x-w/2} {f(y-h*t)}Q{x} {f(y-h*t+e*1.7)} {x+w/2} {f(y-h*t)}",stroke=OCHD,w=2,op=0.4) for t in(0.15,0.3,0.45,0.6,0.75))+shp(f"M{x-w/2} {y-e*0.2}Q{x} {y+e*1.6} {x+w/2} {y-e*0.2}V{y-e*0.2-h*0.1}Q{x} {y+e*1.6-h*0.1} {x-w/2} {y-e*0.2-h*0.1}Z",m("#a3a79f"),3.6)
    for k in range(-5,6): u=k/5.6; X=x+w/2*u; dy=e*0.85*(1-u*u); b+=shp(rr(X-7*(1-abs(u)*0.4),y-h*0.72+dy,14*(1-abs(u)*0.4),22,1),"#ffcf7a" if night else "#3a2a20",2.6)+(shp(rr(X-7*(1-abs(u)*0.4),y-h*0.48+dy,14*(1-abs(u)*0.4),20,1),"#3a2a20",2.6) if k%2 else "")
    b+=shp(rr(x-34,y-h*0.36+e*0.7,68,h*0.36,1),m("#c3c6bd"),4)+shp(f"M{x-24} {y+e*0.72}V{y-h*0.2+e*0.7}A24 24 0 0 1 {x+24} {y-h*0.2+e*0.7}V{y+e*0.72}Z",m(WDD),4)+line(f"M{x} {y-h*0.3+e*0.7}V{y+e*0.72}",2.6)+shp(rr(x-28,y-h*0.33+e*0.7,56,16,1),m(CIND),2.6)
    rh=h*0.26; o=w*0.06; Y=y-h; T=m(TIL); b+=shp(f"M{x-w/2-o} {Y+4}Q{x} {Y+e*2.1} {x+w/2+o} {Y+4}L{x+w*0.38} {Y-rh*0.6}Q{x} {Y-rh*0.6-e*0.9} {x-w*0.38} {Y-rh*0.6}Z",T,4.6)
    for i in range(41): u=i/40*2-1; X1=x+(w/2+o)*u; Y1=Y+4+(e*2.1-4)/2*(1-u*u); a=math.acos(max(-1,min(1,u))); X2=x+w*0.38*u; Y2=Y-rh*0.6+ (e*0.42)*(1-u*u); b+=line(f"M{f(X1)} {f(Y1)}L{f(X2)} {f(Y2)}",3,mix(T,"#0f1418",0.45))
    return b+shp(f"M{x-w*0.38} {Y-rh*0.6}Q{x} {Y-rh*0.6-e*0.9} {x+w*0.38} {Y-rh*0.6}Q{x} {Y-rh*0.6+e*0.86} {x-w*0.38} {Y-rh*0.6}Z",m("#6b4a38"),4)+path(f"M{x-w*0.38} {Y-rh*0.6}Q{x} {Y-rh*0.6-e*0.9} {x+w*0.38} {Y-rh*0.6}Q{x} {Y-rh*0.6+e*0.86} {x-w*0.38} {Y-rh*0.6}Z","none",mix(T,"#ffffff",0.2),2)
def sheep(c=WH): return "".join(o_(f"M{x} -14V-1H{x+4}V-14Z",INK,0.6) for x in(-14,-7,6,12))+blob(0,-22,22,12,c,5,1.2,12)+o_("M18 -30C26 -34 32 -28 32 -22C28 -18 22 -20 18 -24Z",SKND,0.9)+o_("M17 -31C12 -36 10 -30 14 -27Z",SKND,0.7)+circle(26,-26,1,INK)
def p_you():
    b=sky(W0,560,[(0,"#6d5f86",1),(0.4,"#d97a5c",1),(0.75,"#f4b56a",1),(1,"#fbe0a0",1)])+glow(300,400,420,"#ffe7a6",0.85)+circle(300,380,62,CIN,1,f'stroke="{INK}" stroke-width="3"')+path(hills(W0,360,90,6,8),"#8f6a7c",INK,2.4)+fogbank(W0,430,80,"#fbe0a0",0.7,4)+path(hills(W0,470,40,12,7),"#6b7a5e",INK,3)
    b+=cloud(620,110,0.7,"#f7cfa0",INK,2.6)+cloud(200,170,0.5,"#f7cfa0",INK,2.4)+"".join(bird(x,y,s,INK,3) for x,y,s in((470,240,1),(520,216,0.8),(560,250,0.8),(610,224,0.6)))
    b+=smoke_(770,300,1.0,SH,0.75)+smoke_(850,310,0.8,SH,0.6)+tulou(800,610,440,230)+tulou(420,540,190,90)
    b+=path("M-20 600C200 560 420 640 640 640S960 620 1110 640V900H-20Z","#93a35a",INK,4)+path("M-20 700C200 660 420 720 640 716S960 700 1110 730V900H-20Z","#c9a86a",INK,3.6)+"".join(rice(x,y,1,"#6f8a4a",x,True) for x,y in((60,660),(130,650),(210,646),(300,652),(560,690),(640,694),(930,690),(1000,700),(1050,696)))
    b+=g(buffalo("#4f4a50"),"translate(560 850) scale(4.1)")+put_(540,694,250,top=CIN,bottom=IND,head="tufts",hs=1.3,seat=True,hip=(-2,-30),p1=(18,-6),p2=(12,-6),h1=(24,-66),h2=(20,-68),blush=True,roll=True,bare=True,front=line("M6 -66L34 -64",2.6,INK)+line("M6 -66L34 -64",1.4,GAM))
    b+=g(sheep(),"translate(200 830) scale(2)")+g(sheep("#efe3c8"),"translate(96 800) scale(1.7)")+g(sheep(),"translate(310 860) scale(1.6)")+g(rooster(),"translate(930 800) scale(1.5)")+g(hen(),"translate(1000 822) scale(1.4)")+willow(66,700,420,6,"#8a9a4a")
    return b
def actor(x,y,h,flip,top,bottom,hc,flags=True,**k):
    bk="".join(line(f"M-4 -70L{-22+i*9} {-112+abs(i-1.5)*5}",1)+o_(f"M{-22+i*9} {-112+abs(i-1.5)*5}l12 5l-11 7Z",c,0.7) for i,c in enumerate((CIN,GAM,AZ,MAL))) if flags else ""; mid=o_("M-8 -99C-6 -112 8 -112 9 -99L5 -95H-5Z",hc,0.9)+"".join(circle(q,-108+abs(q)*0.4,2,CIN,1,f'stroke="{INK}" stroke-width="0.6"') for q in(-6,0,6))
    return put_(x,y,h,flip,garb="robe",top=top,trim=GAM,head="topknot",wide=True,back=bk,front=mid+k.pop("front",""),sash=bottom,**k)
def p_xu():
    b=sky(W0,520,[(0,"#101a33",1),(0.6,"#35365e",1),(1,"#a8606a",1)])+stars(W0,260,50,9)+path(hills(W0,420,34,7),"#1d2745",INK,2)+shop(-90,520,330,250,54,mix(TIL,"#141d38",0.5),"#59607c",wc="#f0b765",wood_="#221c26",two=False)+shop(860,520,330,250,54,mix(TIL,"#141d38",0.5),"#59607c",wc="#f0b765",wood_="#221c26",two=False)+"".join(lattice(x,340,50,60,"grid","#221c26","#f0b765",3,5,cell=14) for x in(20,110,930,1010))
    b+=pool(540,430,560,"#ffb95a",0.8)+rect(-10,520,W0+20,370,"#1c2b4c")
    b+=rect(290,250,500,330,"#7a2b26")+"".join(line(f"M{310+i*32} 262V560",3,"#4a1a1a",0.6) for i in range(15))+rect(300,250,480,60,GAM)+"".join(path(f"M{300+i*48} 250h48v34q-24 34 -48 0Z",(CIN,MAL,AZ)[i%3],INK,3) for i in range(10))+shp(rr(372,330,336,56,3),AZD,4)+text("臺舞歌","ming",42,540,374,GAM,0.4)
    b+=col_(286,230,570,24,CIN)+col_(794,230,570,24,CIN)+shp("M240 566H840L860 612H220Z","#a9744a",5)+line("M236 588H844",3)+"".join(shp(rr(262+i*82,612,16,96,1),WDD,3.6) for i in range(8))+roof(276,236,528,104,60,64,40,TIL,ends="owl",ridge=16)+"".join(lantern(x,258,0.56,CIN,True) for x in(330,420,660,750))
    b+=actor(430,566,190,False,CIN,GAM,GAM,h1=(26,-76),h2=(-18,-60),p1=(16,0),p2=(-10,0),front=line("M10 -84L52 -58",1.6,WDL)+o_("M50 -60l10 3l-6 5Z","#c7ccc6",0.6))+actor(650,566,190,True,WH,AZ,AZL,False,h1=(24,-84),h2=(16,-56),p1=(12,0),p2=(-8,0),fem=True)
    b+="".join(line(f"M{f(540+x)} {f(630+i*13)}h{f(l)}",5,c,0.8-i*0.03) for i in range(15) for x,l,c in [(rnd(i).uniform(-270,200),rnd(i+40).uniform(30,120),("#ffcf7a","#e07c4c","#ffe7b0")[i%3])])+water(W0,640,240,8,["#46608f","#ffcf7a","#0f1830"],40)
    def boat(x,y,s,people): return "".join(people)+g(shp("M-210 -40C-150 0 150 0 220 -56L196 14C150 44 -140 44 -176 10Z","#3a2a28",5)+line("M-190 -22C-120 8 120 8 200 -34",3,"#a9744a"),f"translate({x} {y}) scale({s})")
    P=lambda x,y,h,fl,c,hd="topknot",**k: put_(x,y,h,fl,garb="robe",top=c,trim=SH,head=hd,**k)
    b+=boat(190,760,1,[P(70,776,210,False,"#3d4a78","cloth",hc="#59607c"),P(140,776,220,False,"#6b3a44","bun",fem=True),P(212,776,206,False,"#2f5a58","fang"),kid(282,776,170,top="#a5523f",bottom=IND,h1=(16,-86))])+boat(890,752,1,[P(800,768,210,True,"#5a3f5e","bun",fem=True),P(872,768,216,True,"#3b5a48","topknot"),P(944,768,206,True,"#7a4a30","cloth",hc=AZD),P(1020,768,216,True,"#2f3f6b","hat",hc="#8a7440")])
    b+=boat(540,850,1.15,[P(420,868,230,False,"#2c3a63","fang"),P(500,868,236,False,"#7a3b45","bun",fem=True),kid(580,868,190,top=GAM,bottom=MALD),P(650,868,230,True,"#41604f","scarf",hc="#a5523f",fem=True)])
    return b
def p_hai():
    b=rect(0,0,W0,H0,"#2b2740")+"".join(line(f"M0 {y}H{W0}",2,"#1a1730",0.6) for y in range(90,640,90))+rect(-10,640,W0+20,240,"#3a2d3a")+"".join(line(f"M-10 {y}H{W0+10}",2.4,"#1f1826",0.8) for y in(690,760,840))
    b+=beam("M-20 40H1100",32,"#4a3340")+pool(560,470,640,"#ffad4f",0.85)+pool(560,470,260,"#ffe0a0",0.7)
    W=lattice(90,150,220,250,"ice",WDD,"#5f7fa8",6,13,3,cell=42); b+=W+clip("M90 150h220v250h-220Z",circle(236,216,40,"#f7efd2",0.92)+glow(236,216,120,"#f7efd2",0.5))+clip("M90 150h220v250h-220Z",g(bamboo(120,420,250,3,4,"#2f4a58",24,8),"","opacity=\"0.8\""))+lattice(90,150,220,250,"ice",WDD,"none",6,13,3,cell=42).replace('fill="none"','fill="none"',1)
    b+=g(canopy_bed(),"translate(610 170) scale(0.52)")+shp("M716 520C760 494 850 492 1010 516V540H720Z",AZ,4)+line("M740 524C800 506 900 508 1000 526",2.4,GAM)+g(head_("tufts",blush=True,eyes="shut"),"translate(962 500) rotate(76) scale(-2.6 2.6)")
    b+=tbl(420,800,300,150,"#7a4632")+em(bean_lamp(),580,556,0.2)+shp("M640 640L700 636L706 648L642 652Z",IND,3)+shp("M646 630L704 626L710 638L648 642Z",WH,3)+em(blue_white(),470,636,0.05)
    b+=stool(330,828,1.15)+put_(322,830,440,garb="dress",top=CIN,bottom=AZD,trim=SH,head="bun",seat=True,hip=(-4,-34),p1=(18,0),p2=(12,0),h1=(24,-66),h2=(26,-54),tilt=10,front=o_("M16 -60C24 -66 32 -62 36 -52C36 -40 30 -34 20 -36C14 -42 12 -52 16 -60Z",MAL,0.9)+path("M20 -54q6 -4 12 0M20 -46q6 -4 12 0",stroke=GAM,w=0.8)+line("M26 -68L31 -76",0.8,"#d6dadc")+line("M31 -76C38 -72 34 -64 30 -60",0.5,CIN))
    b+=stool(830,822,1.1)+put_(838,824,420,flip=True,garb="robe",top="#5b6f8c",trim=SH,head="topknot",beard=True,seat=True,hip=(-4,-33),p1=(18,0),p2=(12,0),h1=(24,-58),h2=(28,-60),wide=True,front=g(shp("M-11 -8L0 -5L11 -8V7L0 10L-11 7Z",WH,0.9)+line("M0 -5V10M-9 -4L-2 -2M-9 -1L-2 1M2 -2L9 -4M2 1L9 -1",0.5),"translate(28 -66) rotate(6)"))
    b+=em(bamboo_basket(),180,812,0.13)+"".join(circle(156+i*20,794-(i%2)*8,12,c,1,f'stroke="{INK}" stroke-width="2.6"') for i,c in enumerate((CIN,GAM,AZL)))
    return b
PLATES=[  # key, branch, hour name, title zh, title en, hours, place zh, place en, quote zh, source zh, source en, translation, fn, accent
("zi","子","夜半","夜市","Night market","23:00–1:00","城中街巷","town lane","夜市直至三更盡，才五更又復開張。","《東京夢華錄》","Dreams of the Eastern Capital (12th century)","The night market runs to the end of the third watch, and opens again as soon as the fifth begins.",p_zi,IND),
("chou","丑","雞鳴","磨豆腐","Grinding beans for tofu","1:00–3:00","村中作坊","village workshop","凡為豉、為醬、為腐，皆於大豆中取質焉。","《天工開物・乃粒》","Tiangong kaiwu (1637)","Fermented beans, sauce and curd all take their substance from the soybean.",p_chou,OCHD),
("yin","寅","平旦","報曉","The dawn call","3:00–5:00","北方胡同與四合院門","northern lane and courtyard gate","每日交五更，諸寺院行者打鐵牌子或木魚循門報曉","《東京夢華錄》","Dreams of the Eastern Capital (12th century)","Each day at the fifth watch, temple attendants go from door to door striking an iron plate or a wooden fish to announce the dawn.",p_yin,"#6d5f86"),
("mao","卯","日出","犁田","Ploughing the paddy","5:00–7:00","西南山地梯田與吊腳樓","southwestern terraces and stilt houses","今天下育民人者，稻居什七","《天工開物・乃粒》","Tiangong kaiwu (1637)","Of the grain that feeds people today, rice makes up seven parts in ten.",p_mao,MALD),
("chen","辰","食時","灶下","At the stove","7:00–9:00","江南灶間","kitchen south of the Yangzi","生人不能久生而五穀生之","《天工開物・乃粒》","Tiangong kaiwu (1637)","People cannot live long on their own; the five grains keep them alive.",p_chen,CIND),
("si","巳","隅中","紡紗","Spinning cotton","9:00–11:00","黃土高原窯洞","cave dwellings on the loess plateau","織機十室必有，不必具圖。","《天工開物・乃服》","Tiangong kaiwu (1637)","Every ten households are sure to have a loom; there is no need to draw one.",p_si,OCH),
("wu","午","日中","日中為市","Market at noon","11:00–13:00","臨街店鋪","shopfronts on a market street","日中為市","《易經・繫辭下》","Book of Changes, Appended Phrases","At midday they held a market.",p_wu,CIN),
("wei","未","日昳","村塾","The village school","13:00–15:00","徽州宅院的天井廳堂","hall beside a skywell, Huizhou","玉不琢，不成器。人不學，不知義。","《三字經》","Three Character Classic","Jade uncut makes no vessel; a person untaught does not know what is right.",p_wei,MALD),
("shen","申","晡時","茶亭","Tea on the bridge","15:00–17:00","閩浙廊橋","Zhejiang–Fujian hills","用山水上，江水中，井水下。","《茶經》","Classic of Tea (8th century)","Mountain water is best, river water middling, well water last.",p_shen,AZD),
("you","酉","日入","牛羊下來","Coming home","17:00–19:00","閩西土樓","earth buildings, western Fujian","日之夕矣、羊牛下來。","《詩經・王風・君子于役》","Book of Songs","The day turns to evening; the sheep and oxen come down.",p_you,"#a5523f"),
("xu","戌","黃昏","社戲","Opera by the water","19:00–21:00","江南水鄉戲臺","waterside stage in canal country","樓台上下火照火，車馬往來人看人。","《陶庵夢憶》引《水滸傳》","The Water Margin, as quoted by Zhang Dai (17th century)","Above and below the towers light answers light; as carriages come and go, people watch people.",p_xu,"#35365e"),
("hai","亥","人定","燈下","By lamplight","21:00–23:00","內室","inner room","天道平分晝夜，而人工繼晷以襄事","《天工開物・膏液》","Tiangong kaiwu (1637)","Heaven divides day and night evenly, yet human work goes on by lamplight to see things done.",p_hai,"#4a3340")]
def coinband(x,y,w,h,c,fg): r=h/2; n=round(w/(2*r)); r=w/(2*n); return rect(x,y,w,h,c)+clip(f"M{x} {y}h{w}v{h}h{-w}Z","".join(circle(x+r+i*2*r,y+h/2,r,"none",1,f'stroke="{fg}" stroke-width="2.6"')+circle(x+i*2*r,y+h/2,r,"none",1,f'stroke="{fg}" stroke-width="2.6"')+path(f"M{f(x+r+i*2*r-4)} {f(y+h/2)}l4 -4l4 4l-4 4Z",fg) for i in range(n+1)))
def seal(x,y,s,ch,c=CIN,fg=PAPER): return g(shp("M-44 -42C-20 -46 20 -45 44 -43C46 -20 45 20 43 44C20 46 -20 45 -44 43C-46 20 -45 -20 -44 -42Z",c,0.1,c)+line("M-37 -36H37V37H-37Z",2.6,fg)+text(ch,"ming",60,0,22,fg),f"translate({x} {y}) scale({s})")
def plate(i,body=None,quote=True):
    k,br,hr,t,te,tm,pz,pe,q,qs,*_,fn,ac=PLATES[i]; b=rect(0,0,1200,1200,PAPER)+speckle(1200,1200,i*7+3,170,["#8a6b3c","#5d4527"],(0.8,2.6),(0.06,0.24))+line("M24 24H1176V1176H24Z",5)+line("M36 36H1164V1164H36Z",2)
    b+=g(clip(f"M0 0H{W0}V{H0}H0Z",(body or fn())+(slip(q,qs) if quote else "")),"translate(60 60)")+line(f"M60 60H{60+W0}V{60+H0}H60Z",6)+coinband(60,948,1080,30,ac,PAPER)+line("M60 948H1140V978H60Z",3.5)
    return b+seal(122,1072,1.06,br)+text(t,"ming",74,600,1062,INK,0.12,maxw=640)+text(f"{te}  ·  {pe}","felli",34,600,1112,ac,0.01,maxw=780)+text(f"{hr}・{br}時 {tm}","mingr",25,600,1150,INK,0.06,maxw=700)+medalion(1078,1072,46,ac,i)
def medalion(x,y,r,c,i):                                                                                          # a small dial: which of the twelve double hours is this?
    b=circle(x,y,r,PAPER,1,f'stroke="{INK}" stroke-width="4"')
    for k in range(12): a0,a1=math.radians(k*30-15-90),math.radians(k*30+15-90); q=r-7; b+=path(f"M{f(x+q*0.5*math.cos(a0))} {f(y+q*0.5*math.sin(a0))}L{f(x+q*math.cos(a0))} {f(y+q*math.sin(a0))}A{q} {q} 0 0 1 {f(x+q*math.cos(a1))} {f(y+q*math.sin(a1))}L{f(x+q*0.5*math.cos(a1))} {f(y+q*0.5*math.sin(a1))}A{f(q*0.5)} {f(q*0.5)} 0 0 0 {f(x+q*0.5*math.cos(a0))} {f(y+q*0.5*math.sin(a0))}Z",c if k==i else "#e3d3ac",INK,1.8)
    return b
