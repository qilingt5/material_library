"""Twelve kinds of vernacular building, with their parts named in Chinese and English.
Four are drawn from above with a small axonometric helper so that the courtyard plan can be read; the others are elevations."""
from china_plates import *
C30,S30=math.cos(math.radians(30)),0.5
class Iso:
    """x runs right-down (east), y runs left-down (south), z is up; k = pixels per unit."""
    def __init__(s,ox,oy,k): s.ox,s.oy,s.k=ox,oy,k
    def P(s,x,y,z=0): return (s.ox+(x-y)*C30*s.k, s.oy+(x+y)*S30*s.k-z*s.k)
    def poly(s,L,c,w=3.4): return shp("M"+"L".join(f"{f(a)} {f(b)}" for a,b in(s.P(*q) for q in L))+"Z",c,w)
    def ln(s,A,B,w=2,c=INK,op=1): (a,b),(p,q)=s.P(*A),s.P(*B); return line(f"M{f(a)} {f(b)}L{f(p)} {f(q)}",w,c,op)
    def fy(s,x0,x1,y,z0,z1,c,body="",w=3.4): X,Y=s.P(x0,y,z1); return s.poly([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],c,w)+(g(body,f"matrix({C30:.4f} {S30} 0 1 {f(X)} {f(Y)})") if body else "")            # wall facing south
    def fx(s,x,y0,y1,z0,z1,c,body="",w=3.4): X,Y=s.P(x,y1,z1); return s.poly([(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)],c,w)+(g(body,f"matrix({C30:.4f} {-S30} 0 1 {f(X)} {f(Y)})") if body else "")            # wall facing east
    def box(s,x0,x1,y0,y1,z0,z1,c,by="",bx="",top=None): return s.fy(x0,x1,y1,z0,z1,c,by)+s.fx(x1,y0,y1,z0,z1,mix(c,INK,0.16),bx)+s.poly([(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],top or mix(c,"#ffffff",0.2))
    def slope(s,A,B,C,D,c=TIL,n=None):                                                                            # ridge A-B, eave D-C, with tile rows
        a,b,q,d=[s.P(*p) for p in(A,B,C,D)]; n=n or max(4,round(math.dist(a,b)/9)); L="".join(f"M{f(lerp(a[0],b[0],i/n))} {f(lerp(a[1],b[1],i/n))}L{f(lerp(d[0],q[0],i/n))} {f(lerp(d[1],q[1],i/n))}" for i in range(1,n))
        return s.poly([A,B,C,D],c)+line(L,1.7,mix(c,"#0f1418",0.5))+line(f"M{f(d[0])} {f(d[1])}L{f(q[0])} {f(q[1])}",5,mix(c,"#ffffff",0.25))+line(f"M{f(d[0])} {f(d[1])}L{f(q[0])} {f(q[1])}",1.6)
    def hall(s,x0,x1,y0,y1,h,r,ax,wall=BRK,c=TIL,e=2.4,by="",bx="",z=0,ridge=6):
        H=z+h; t=H+r
        if ax=="x":
            m=(y0+y1)/2; dz=e*r/((y1-y0)/2); E=H-dz
            return s.slope((x0-e*0.6,m,t),(x1+e*0.6,m,t),(x1+e*0.6,y0-e,E),(x0-e*0.6,y0-e,E),mix(c,INK,0.25))+s.fy(x0,x1,y1,z,H,wall,by)+s.poly([(x1,y0,z),(x1,y1,z),(x1,y1,H),(x1,m,t-0.6),(x1,y0,H)],mix(wall,INK,0.16))+(s.fx(x1,y0,y1,z,H,"none",bx,0.01) if bx else "")+s.slope((x0-e*0.6,m,t),(x1+e*0.6,m,t),(x1+e*0.6,y1+e,E),(x0-e*0.6,y1+e,E),c)+s.ln((x0-e*0.6,m,t),(x1+e*0.6,m,t),ridge+4)+s.ln((x0-e*0.6,m,t),(x1+e*0.6,m,t),ridge,mix(c,"#ffffff",0.2))
        m=(x0+x1)/2; dz=e*r/((x1-x0)/2); E=H-dz
        return s.slope((m,y0-e*0.6,t),(m,y1+e*0.6,t),(x0-e,y1+e*0.6,E),(x0-e,y0-e*0.6,E),mix(c,"#ffffff",0.1))+s.poly([(x0,y1,z),(x1,y1,z),(x1,y1,H),(m,y1,t-0.6),(x0,y1,H)],wall)+(s.fy(x0,x1,y1,z,H,"none",by,0.01) if by else "")+s.fx(x1,y0,y1,z,H,mix(wall,INK,0.16),bx)+s.slope((m,y0-e*0.6,t),(m,y1+e*0.6,t),(x1+e,y1+e*0.6,E),(x1+e,y0-e*0.6,E),c)+s.ln((m,y0-e*0.6,t),(m,y1+e*0.6,t),ridge+4)+s.ln((m,y0-e*0.6,t),(m,y1+e*0.6,t),ridge,mix(c,"#ffffff",0.2))
    def put(s,body,x,y,z=0,k=1,flip=False): a,b=s.P(x,y,z); return g(body,f"translate({f(a)} {f(b)}) scale({f2(-k if flip else k)} {f2(k)})")
def mullions(w,h,n,c=CIND,bg="#f3e3b8",base=0.3):                                                                 # a run of door leaves, seen on a wall w x h px
    q=w/n; return rect(0,0,w,h,c)+"".join(rect(i*q+2.4,3,q-4.8,h*(1-base)-5,bg)+line(f"M{f(i*q+q/2)} 3V{f(h*(1-base)-2)}M{f(i*q+2)} {f(h*0.24)}H{f(i*q+q-2)}M{f(i*q+2)} {f(h*0.46)}H{f(i*q+q-2)}",1.4,c)+line(f"M{f(i*q)} 0V{f(h)}",1.8) for i in range(n))+line(f"M0 0H{f(w)}V{f(h)}H0Z",2.4)
LABELS=[True]
def lab(x,y,tx,ty,zh,en,c=INK):
    """A part name: a dot on the part at (x,y), a thin line, and a small paper tag centred on (tx,ty)."""
    if not LABELS[0]: return ""
    w=max(len(zh)*27,len(en)*9.4)+26; h=62
    return line(f"M{f(x)} {f(y)}L{f(tx)} {f(ty)}",5.4,PAPER)+line(f"M{f(x)} {f(y)}L{f(tx)} {f(ty)}",2,INK)+circle(x,y,6.4,CIN,1,f'stroke="{PAPER}" stroke-width="2.4"')+shp(rr(tx-w/2,ty-h/2,w,h,3),PAPER,2.4)+text(zh,"kai",25,tx,ty-3,INK)+text(en,"felli",20,tx,ty+20,CIND)
def grass(w,h,c="#a9bd84",c2="#8aa56c",seed=1,n=60): r=rnd(seed); return rect(0,0,w,h,c)+"".join(path(f"M{f(x)} {f(y)}q3 -9 0 -12M{f(x+5)} {f(y)}q0 -8 5 -10",stroke=c2,w=2.4) for x,y in((r.uniform(0,w),r.uniform(0,h)) for _ in range(n)))
def h_siheyuan():
    I=Iso(628,196,4.7); b=grass(W0,H0,"#cdbb93","#b39c6e",3,50); G=BRK; R=CIND
    b+=I.poly([(-14,-10,0),(112,-10,0),(112,162,0),(-14,162,0)],"#bfae8b",0.1)+I.poly([(-14,146,0),(112,146,0),(112,164,0),(-14,164,0)],"#a59a86",2.4)
    b+=I.poly([(0,0,0),(100,0,0),(100,142,0),(0,142,0)],"#d6cdb8")+"".join(I.ln((x,0,0),(x,142,0),1.2,"#a89c84",0.6) for x in range(10,100,10))+"".join(I.ln((0,y,0),(100,y,0),1.2,"#a89c84",0.6) for y in range(10,142,10))
    b+=I.fy(0,100,0,0,11,G)+I.fx(0,0,142,0,11,mix(G,INK,0.12))
    b+=I.hall(3,21,7,24,11,6,"x",G,by=mullions(18*4.7,11*4.7,3,R))+I.box(21,79,28,33,0,2,"#c9c5b8")+I.hall(22,78,6,28,17,10,"x",G,by=mullions(56*4.7,17*4.7,10,R,"#ffe2a0"))+I.hall(79,97,7,24,11,6,"x",G,by=mullions(18*4.7,11*4.7,3,R))
    b+=I.hall(4,23,38,88,13,8,"y",G,bx=mullions(50*4.7,13*4.7,9,R))
    b+=I.put(leafy(0,0,150,4,"#7f9a4c",ln=2.6),36,46)+I.put(leafy(0,0,140,9,"#8fae5d",ln=2.6),64,46)+I.box(46,54,62,70,0,4,"#8f958f",top="#5e8ea3")+I.put(put_(0,0,46,garb="dress",top=CIN,bottom=AZD,head="bun"),58,80)+I.put(kid(0,0,34,top=GAM,bottom=MAL,h1=(18,-80)),44,82)
    b+=I.hall(77,96,38,88,13,8,"y",G,bx="",by="")
    b+=I.box(0,42,102,104,0,11,G,top=TIL)+I.hall(43,57,99,107,14,6,"x",R,c=TIL,by=mullions(14*4.7,14*4.7,2,MALD,"#38695a",0.5))+I.box(58,100,102,104,0,11,G,top=TIL)
    b+=I.hall(0,82,124,142,11,7,"x",G,by="".join(shp(rr(20+i*52,12,16,12,1),"#3a332e",2) for i in range(7)))+I.hall(83,97,123,144,15,8,"x",G,by=shp(rr(12,18,42,53,1),CIND,2.6)+line("M33 18V71",2)+circle(29,46,2.4,BRASS_L)+circle(37,46,2.4,BRASS_L)+rect(12,10,42,8,MALD))+I.fx(100,0,142,0,11,mix(G,INK,0.2))
    b+=I.put(put_(0,0,46,top=OCH,bottom=IND,head="hat",front=pole(basket(22,18,24),basket(22,18,24))),66,156)+I.put(put_(0,0,46,flip=True,garb="robe",top=AZ,head="fang"),92,154)
    P=lambda *a: I.P(*a)
    return b+lab(*P(50,20,24),760,92,"正房","main hall")+lab(*P(14,60,18),236,300,"廂房","side wings")+lab(*P(10,16,16),420,120,"耳房","ear rooms")+lab(*P(50,104,18),150,440,"垂花門","inner gate")+lab(*P(50,84,0),930,560,"內院","inner courtyard")+lab(*P(46,133,17),120,730,"倒座房","facing row")+lab(*P(90,144,8),760,800,"大門","street gate")
def h_yaodong():
    I=Iso(560,150,7.2); b=rect(0,0,W0,H0,"#dcb273"); r=rnd(4); b+="".join(path(f"M-20 {y}C{300} {y-26} 700 {y+30} 1110 {y-10}",stroke="#c49552",w=3,op=0.5) for y in range(30,900,46))
    b+="".join(g("".join(rice(i*24,j*18,0.55,"#8fae5d",i+j*9,True) for i in range(n) for j in range(3)),f"translate({x} {y})") for x,y,n in((60,120,9),(820,120,8),(60,800,10)))
    a,q,d=8,72,24; op=[(a,a,0),(q,a,0),(q,q,0),(a,q,0)]; O="M"+"L".join(f"{f(x)} {f(y)}" for x,y in(I.P(*p) for p in op))+"Z"; k=7.2; W=(q-a)*k; H=d*k
    def arches(w,h,door_at=(0,1,2)): 
        o=""
        for i in range(3):
            x=w*(0.18+0.32*i); R=42; y=h; t=h-104; o+=shp(f"M{x-R-7} {y}V{t+R}A{R+7} {R+7} 0 0 1 {x+R+7} {t+R}V{y}Z","#b9a88a",2.6)+shp(f"M{x-R} {y}V{t+R}A{R} {R} 0 0 1 {x+R} {t+R}V{y}Z","#f6e8c2",3)+clip(f"M{x-R} {y}V{t+R}A{R} {R} 0 0 1 {x+R} {t+R}V{y}Z","".join(line(f"M{x-R} {t+j*12}H{x+R}",2.4,WDD) for j in range(1,4))+"".join(line(f"M{x-R+j*12} {t}V{t+R}",2.4,WDD) for j in range(1,7)))+rect(x-R,t+R-2,2*R,5,WDD)+shp(rr(x+4,t+R+3,30,y-t-R-3,1),CIND,2.6)+lattice(x-R+6,t+R+8,34,26,"grid",WDD,"#f6e8c2",2,3,cell=10)+circle(x-R+23,t+R+21,6,CIN)
        return o+line(f"M0 {h*0.26}H{w}",3,OCHD,0.4)
    inner=I.fy(a,q,a,-d,0,"#d29a54",arches(W,H))+I.fx(a,a,q,-d,0,"#bf8646",arches(W,H))+I.poly([(a,a,-d),(q,a,-d),(q,q,-d),(a,q,-d)],"#e6c48e")+I.poly([(24,24,-d),(56,24,-d),(56,56,-d),(24,56,-d)],"#c9b083",2)
    inner+=I.put(put_(0,0,84,garb="dress",top=AZ,bottom=OCH,head="scarf",hc=CIN),22,52,-d)+I.put(hen(),46,24,-d,0.62)+I.put(hen("#f0cf7a"),52,28,-d,0.4)+I.put(jar(0,0,0.5,"#6b4a34"),16,30,-d)+I.put(g(pig(),"scale(0.9)"),30,62,-d)
    b+=clip(O,inner)
    b+=I.put(leafy(0,0,230,6,"#7f9a4c",ln=3),42,42,-d)
    for A,B in(((a,a),(q,a)),((a,a),(a,q))): b+=I.ln((*A,1.6),(*B,1.6),17)+I.ln((*A,1.6),(*B,1.6),11,TIL)
    b+=I.fy(a,q,q,0,3.2,"#c99a5a","")+I.fx(q,a,q,0,3.2,"#b98a4c","")+I.ln((a,q,3.6),(q,q,3.6),15)+I.ln((a,q,3.6),(q,q,3.6),9.6,TIL)+I.ln((q,a,3.6),(q,q,3.6),15)+I.ln((q,a,3.6),(q,q,3.6),9.6,TIL)
    b+=I.poly([(80,54,0),(80,64,0),(118,64,0),(118,54,0)],"#8a5f34")+I.poly([(80,54,0),(118,54,0),(80,54,-7)],"#a87440",2.6)+"".join(I.ln((82+i*5.4,54.6,-6+i*0.9),(82+i*5.4,63.6,-6+i*0.9),2.6,"#e6c48e",0.8) for i in range(7))+I.put(put_(0,0,84,flip=True,top=OCH,bottom=IND,head="cloth",hc=SH,front=pole(basket(24,18,26),basket(24,18,26))),108,59)
    b+=I.put(smoke_(0,0,0.7,SH,0.8),18,3)+I.put(smoke_(0,0,0.6,SH,0.7),54,3)+I.put(bare(0,0,200,5,"#6b4e3a",5),4,92)
    P=lambda *z: I.P(*z)
    return b+lab(*P(40,a,-16),850,190,"窯洞","dug-out rooms")+lab(*P(24,40,-d),160,560,"天井院","sunken yard")+lab(*P(a,40,1.6),250,150,"護崖牆","tiled parapet")+lab(*P(98,59,-2),960,560,"坡道","entry ramp")+lab(*P(42,42,8),640,70,"院心樹","yard tree")
def h_huizhou():
    I=Iso(560,268,5.5); k=5.5; b=sky(W0,H0,[(0,"#cfe0dc",1),(1,"#eef0dc",1)])+path(hills(W0,250,90,4,8),"#9dbdb6",INK,2)+fogbank(W0,330,110,WH,0.8,5)+rect(0,420,W0,500,"#b9c79a")+g(grass(W0,460,"#b9c79a","#93a872",3,40),"translate(0 420)")
    X,Y,H=58,80,40; b+=I.poly([(-4,-4,0),(X+6,-4,0),(X+6,Y+16,0),(-4,Y+16,0)],"#c9c6b8",2.4)
    b+=I.fy(0,X,0,0,H,SH)+I.fx(0,0,Y,0,H,mix(SH,INK,0.08))
    def steps(x,front=True):                                                                                    # one side wall, its top stepping down like horses' heads
        T=[(0,H+1),(12,H+6),(28,H+11)]; L=[]; mid=Y/2
        Z=[(0,8,H+1),(8,18,H+6),(18,30,H+11),(30,34,H+5),(34,52,H-3),(52,58,H+3),(58,70,H+8),(70,76,H+4),(76,Y,H)]
        pts=[(x,0,0)]; 
        for y0,y1,z in Z: pts+=[(x,y0,z),(x,y1,z)]
        pts+=[(x,Y,0)]; o=I.poly(pts,mix(SH,INK,0.1) if front else SH)
        return o+"".join(I.ln((x,y0-0.6,z+0.6),(x,y1+0.6,z+0.6),12)+I.ln((x,y0-0.6,z+0.6),(x,y1+0.6,z+0.6),7,TIL) for y0,y1,z in Z)
    b+=steps(0,False)
    b+=I.slope((1,18,H+6),(X-1,18,H+6),(X-1,2,H-2),(1,2,H-2),mix(TIL,INK,0.2))+I.fy(2,X-2,32,0,H-3,WD,mullions((X-4)*k,(H-3)*k*0.46,9,WD,"#f3e3b8")+g(mullions((X-4)*k,(H-3)*k*0.46,7,WDD,"#e9d4a0",0.4),f"translate(0 {(H-3)*k*0.54})"))+I.slope((1,18,H+6),(X-1,18,H+6),(X-1,33.4,H-4),(1,33.4,H-4))+I.ln((1,18,H+6),(X-1,18,H+6),9)+I.ln((1,18,H+6),(X-1,18,H+6),5,TILL)
    b+=I.poly([(14,34,0),(X-14,34,0),(X-14,52,0),(14,52,0)],"#8f9a94")+I.fx(14,33,54,0,H-6,WD,mullions(21*k,(H-6)*k*0.44,4,WD))+I.slope((1,32,H+1),(1,54,H+1),(15.4,54,H-6),(15.4,32,H-6))+I.slope((X-1,32,H+1),(X-1,54,H+1),(X-15.4,54,H-6),(X-15.4,32,H-6),mix(TIL,INK,0.2))
    b+=I.slope((1,65,H+2),(X-1,65,H+2),(X-1,53,H-6),(1,53,H-6),mix(TIL,INK,0.2))+I.slope((1,65,H+2),(X-1,65,H+2),(X-1,Y-1,H-3),(1,Y-1,H-3))+I.ln((1,65,H+2),(X-1,65,H+2),9)+I.ln((1,65,H+2),(X-1,65,H+2),5,TILL)
    w=X*k; gate=shp(rr(w/2-34,H*k-116,68,116,1),"#6b4a38",3)+line(f"M{w/2} {H*k-112}V{H*k}",2.4)+line(f"M{w/2-42} {H*k}V{H*k-122}H{w/2+42}V{H*k}",9,INK)+line(f"M{w/2-42} {H*k}V{H*k-122}H{w/2+42}V{H*k}",5,"#8c9490")+shp(f"M{w/2-66} {H*k-150}H{w/2+66}L{w/2+48} {H*k-172}H{w/2-48}Z",TIL,3)+rect(w/2-44,H*k-150,88,18,"#a3a79f")+line(f"M{w/2-44} {H*k-150}h88v18h-88Z",2.4)+"".join(shp(rr(x,44,22,30,1),"#3a332e",2.6)+line(f"M{x-6} 40h34",4) for x in(46,w-68))
    b+=I.fy(0,X,Y,0,H,SH,gate)+I.ln((0,Y,H+0.8),(X,Y,H+0.8),13)+I.ln((0,Y,H+0.8),(X,Y,H+0.8),8,TIL)+steps(X)
    b+=I.put(put_(0,0,92,garb="dress",top="#d98a78",bottom=MALD,head="bun"),24,94)+I.put(kid(0,0,64,top=CIN,bottom=AZ),36,94)+bamboo(960,820,330,5,3,gap=22,w=8)+rock(1000,830,110,60)
    P=lambda *z: I.P(*z)
    return b+lab(*P(X,24,H+11),900,230,"馬頭牆","horse-head wall")+lab(*P(29,42,H-10),200,250,"天井","skywell")+lab(*P(29,Y,28),300,800,"門罩","gate hood")+lab(*P(10,Y,31),110,560,"小高窗","small high window")+lab(*P(29,24,H+2),720,80,"堂屋","main hall")
def h_seal():
    I=Iso(540,296,7.4); k=7.4; b=sky(W0,H0,[(0,"#bcd8dd",1),(1,"#f1ecd2",1)])+path(hills(W0,250,70,9,8),"#a9b98a",INK,2)+rect(0,400,W0,500,"#cdb98a")+g(grass(W0,480,"#cdb98a","#a8966a",8,44),"translate(0 400)"); E_="#d2a266"; N_=52
    b+=I.poly([(-4,-4,0),(N_+5,-4,0),(N_+5,N_+12,0),(-4,N_+12,0)],"#bfae8b",2)
    b+=I.fy(0,N_,0,0,28,E_)+I.fx(0,0,N_,0,24,mix(E_,INK,0.12))+I.poly([(14,18,0),(38,18,0),(38,46,0),(14,46,0)],"#c2b9a2")
    b+=I.hall(1,N_-1,1,19,29,8,"x",E_,by=g(mullions(24*k,14*k,6,CIND),f"translate({13*k} 0)")+g(mullions(24*k,12.4*k,6,CIND,"#f3e3b8",0.4),f"translate({13*k} {16*k})"))
    b+=I.slope((4,17,28),(4,44,28),(0,44,24.6),(0,17,24.6),TILL)+I.fx(14,19,44,0,23,WD,mullions(25*k,10*k,5,CIND)+g(mullions(25*k,10*k,5,CIND,"#f3e3b8",0.4),f"translate(0 {13*k})"))+I.slope((4,17,28),(4,44,28),(16,44,21.6),(16,17,21.6))+I.ln((4,17,28),(4,44,28),9)+I.ln((4,17,28),(4,44,28),5,TILL)
    b+=I.put(jar(0,0,0.62,"#8f8a74"),26,34)+I.put(g(blob(0,-34,24,18,MAL,3,2.6),""),26,34)
    b+=I.poly([(38,44,0),(N_,44,0),(N_,44,24),(48,44,28),(38,44,22)],E_)+I.slope((48,17,28),(48,44,28),(36,44,21.6),(36,17,21.6),mix(TIL,INK,0.2))+I.fx(N_,0,N_,0,24,mix(E_,INK,0.16),"".join(shp(rr(x,30,22,20,1),"#3a2f28",2.6) for x in(60,190,330)))+I.slope((48,17,28),(48,44,28),(N_+2,44,23.4),(N_+2,17,23.4))+I.ln((48,17,28),(48,44,28),9)+I.ln((48,17,28),(48,44,28),5,TILL)
    w=N_*k; h=20*k; b+=I.fy(0,N_,N_,0,20,E_,"".join(line(f"M0 {y}H{w}",1.6,OCHD,0.35) for y in range(24,int(h),24))+shp(rr(w/2-40,h-118,80,118,1),CIND,3.4)+line(f"M{w/2} {h-114}V{h}",2.6)+"".join(circle(w/2+s*9,h-58,3.4,BRASS_L) for s in(-1,1))+rect(w/2-40,h-132,80,14,MALD)+line(f"M{w/2-40} {h-132}h80v14h-80Z",2.4)+couplet(w/2-74,h-112,26,96,"家和萬事興")+couplet(w/2+48,h-112,26,96,"人勤百業旺"))
    b+=I.fx(N_,44,N_,0,20,mix(E_,INK,0.16))+I.slope((0,N_-3,22),(N_,N_-3,22),(N_+0.6,N_+2.6,19.4),(-0.6,N_+2.6,19.4))
    b+=I.put(put_(0,0,112,garb="short",top=IND,bottom=HEMP,head="cloth",hc=CIN),14,60)+I.put(g(dog(),"scale(0.9)"),24,62)+pine(990,860,400,4)
    P=lambda *z: I.P(*z)
    return b+lab(*P(26,10,37),830,120,"正房","main hall, two storeys")+lab(*P(4,30,28),140,290,"耳房","side rooms")+lab(*P(26,34,8),300,110,"天井","small skywell")+lab(*P(N_,30,12),930,460,"夯土牆","rammed-earth wall")+lab(*P(26,N_,8),170,790,"大門","single door")
def h_canal():
    b=sky(W0,470,[(0,"#b5d3d6",1),(1,"#f3ecd3",1)])+path(hills(W0,330,30,4),"#a9c3b8",INK,1.8)
    def house(x,w,h,c=SH,win=1,y=560,rh=64,st=2): return rect(x,y-h,w,h,c)+line(f"M{x} {y}V{y-h}H{x+w}V{y}",3.6)+(roof(x,y-h*0.52,w,28,2,18,4,TIL,ridge=6,ln=3.4) if st==2 else "")+"".join(lattice(x+w*(0.12+0.44*i),y-h+22,w*0.32,h*0.2,"grid",WDD,"#f0dfae",3,5,cell=13) for i in range(2))+roof(x,y-h,w,rh,14,20,8,TIL,ridge=11,ln=3.6)
    b+=house(-30,190,270)+house(150,170,310)+house(312,150,240,st=1)+house(640,190,300)+house(820,170,250)+house(980,160,320)
    b+=horsehead(452,560,180,320,3)
    b+="".join(door(x,470,w,90,WD,False,WDD,pegs=False) for x,w in((40,60),(200,66),(680,70),(870,64)))+shp(rr(312,470,150,90,1),"#4a352a",3)+"".join(shp(rr(q,484,20,40,1),c,2) for q,c in((326,CIN),(352,AZ),(378,GAM),(404,MAL),(430,SH)))+banner(480,360,38,130,"茶館",AZD)+"".join(lantern(x,416,0.36,CIN,False) for x in(120,300,660,850))
    b+=shp("M-20 556H1110V624H-20Z","#b9bab0",3.6)+brick(-20,558,1130,64,64,21,"#b0b2a8",4,1.6,0.6)+water(W0,620,260,7,["#eef6ee","#6f9fae","#3f6f82"],80)
    b+="".join(shp(f"M{210+i*22} {568+i*15}H{330+i*22}V{590+i*15}H{210+i*22}Z","#cfd0c6",3) for i in range(5))
    b+="".join(line(f"M{x} {644+j*22}h{l}",4,"#e9efe6",0.5) for x,l,j in((60,60,0),(480,70,1),(660,50,0),(560,80,3),(90,70,4)))
    b+=path("M686 660A142 128 0 0 1 970 660V726H686Z","#2d5a6e",op=0.35)+shp("M560 660C640 560 740 470 828 470S1010 560 1110 660V720H970V660A142 128 0 0 0 686 660V720H560Z","#c3c4ba",4)+"".join(line(f"M{f(828+142*math.cos(t))} {f(660-128*math.sin(t))}L{f(828+168*math.cos(t))} {f(660-154*math.sin(t))}",2.6) for t in[i*math.pi/14 for i in range(15)])+line("M660 660A168 154 0 0 1 996 660",2.6)+line("M556 636C640 536 740 446 828 446S1012 536 1112 636",13,INK)+line("M556 636C640 536 740 446 828 446S1012 536 1112 636",8,"#d9d9cf")+"".join(shp(rr(x-7,y-30,14,38,3),"#d9d9cf",3) for x,y in((622,574),(700,506),(784,454),(872,454),(956,504),(1034,572)))
    b+=put_(760,462,128,garb="dress",top=CIN,bottom=IND,head="bun",back=g(umbrella(),"translate(-48 -150) scale(0.095)"))+put_(900,466,122,flip=True,top=OCH,bottom=HEMP,head="hat",front=pole(basket(22,18,24),basket(22,18,24)))
    b+=put_(268,600,110,garb="dress",top=AZ,bottom=OCH,head="scarf",hip=(-8,-34),lean=26,h1=(22,-22),h2=(18,-20),p1=(8,0),p2=(-6,0))+put_(470,794,150,flip=True,top=IND,bottom=HEMP,head="hat",h1=(16,-72),h2=(18,-50))+em(sampan(),400,752,0.29)+willow(60,640,420,5)+g(duck(SH),"translate(620 780)")+g(duck("#c9b38f"),"translate(680 800) scale(0.9)")
    return b+lab(1000,610,930,800,"石拱橋","stone arch bridge")+lab(262,596,170,730,"河埠頭","water steps")+lab(740,210,850,150,"臨水樓","waterside house")+lab(400,540,540,130,"沿河鋪面","canal-front shop")+lab(372,772,190,830,"烏篷船","awning boat")
def h_tulou():
    b=sky(W0,520,[(0,"#a9cdd0",1),(1,"#f3ecd3",1)])+path(hills(W0,300,110,6,8),"#8fb59b",INK,2)+fogbank(W0,360,90,WH,0.7,3)+path(hills(W0,390,50,12,7),"#6f9f7c",INK,2.4)+rect(0,500,W0,400,"#a9bd84")+g(grass(W0,380,"#a9bd84","#83a062",5,50),"translate(0 500)")+path("M430 900C450 800 470 730 500 690H600C640 740 700 820 740 900Z","#dcc79a",INK,2.6)
    b+=tulou(550,690,700,330)+smoke_(420,240,0.9,SH,0.8)+smoke_(660,236,1.0,SH,0.8)+leafy(110,720,250,4)+bamboo(1010,740,330,5,2,gap=20,w=8)
    b+=put_(610,796,120,top=OCH,bottom=IND,head="hat",front=pole(basket(22,18,24),basket(22,18,24)))+put_(470,800,116,flip=True,garb="dress",top=CIN,bottom=MALD,head="scarf",hc=AZ)+g(hen(),"translate(380 780) scale(0.8)")+g(rooster(),"translate(330 770) scale(0.8)")+g(pig(),"translate(930 800) scale(1)")
    x,y,R=946,190,112; b+=circle(x,y,R+12,PAPER,1,f'stroke="{INK}" stroke-width="3"')+circle(x,y,R,"#d8a967",1,f'stroke="{INK}" stroke-width="4"')+circle(x,y,R-9,"#efdcb0",1,f'stroke="{INK}" stroke-width="2"')+"".join(line(f"M{f(x+(R-9)*math.cos(t))} {f(y+(R-9)*math.sin(t))}L{f(x+(R-30)*math.cos(t))} {f(y+(R-30)*math.sin(t))}",2) for t in[i*TAU/28+0.11 for i in range(28)])+circle(x,y,R-30,"#d6cdb8",1,f'stroke="{INK}" stroke-width="2.4"')+circle(x,y,48,"#efdcb0",1,f'stroke="{INK}" stroke-width="2.2"')+"".join(line(f"M{f(x+48*math.cos(t))} {f(y+48*math.sin(t))}L{f(x+34*math.cos(t))} {f(y+34*math.sin(t))}",1.8) for t in[i*TAU/14 for i in range(14)])+circle(x,y,34,"#d6cdb8",1,f'stroke="{INK}" stroke-width="2"')+shp(rr(x-15,y-15,30,30,1),CIN,2.4)+rect(x-9,y+R-32,18,34,"#d6cdb8")+circle(x+36,y+62,5,AZ,1,f'stroke="{INK}" stroke-width="1.6"')
    return b+lab(330,560,170,460,"夯土牆","rammed-earth wall")+lab(705,455,900,470,"小窗在上層","windows only high up")+lab(550,660,780,770,"大門","one main gate")+lab(730,344,560,90,"環形瓦頂","ring roof")+lab(946,190,880,350,"祖堂","ancestral hall (plan)")
def h_stilt():
    b=sky(W0,560,[(0,"#b7d3cf",1),(1,"#f0edd2",1)])+path(hills(W0,250,120,3,8),"#8fb59b",INK,2)+fogbank(W0,330,110,WH,0.8,6)+path(hills(W0,400,60,8,7),"#6f9f7c",INK,2.4)
    b+=path("M-20 480C140 470 260 520 380 590C520 660 700 700 1110 720V900H-20Z","#8fae6d",INK,3.6)+"".join(path(f"M{x} {y}q3 -10 0 -14M{x+6} {y}q0 -9 6 -12",stroke="#5e8250",w=2.6) for x,y in((60,540),(120,600),(60,700),(220,660),(300,760),(140,800),(420,820),(900,790),(1000,830)))+water(W0,800,90,4,["#eef6ee","#6f9fae","#5b93a3"],26)
    W=WD; b+="".join(rock(x,y,70,34,ln=3) for x,y in((470,682),(600,714),(730,740),(860,762),(330,620)))+"".join(col_(x,470,y,20,W,False) for x,y in((330,600),(470,660),(600,694),(730,720),(860,744)))+line("M340 560H856M470 640H856",9,INK)+line("M340 560H856M470 640H856",4.4,W)
    b+=g(buffalo("#5c6063"),"translate(680 716) scale(1.5)")+shp("M250 470H930V452H250Z",mix(W,INK,0.1),4)
    b+=rect(300,250,580,202,W)+"".join(line(f"M{300+i*20} 250V452",1.8,INK,0.4) for i in range(30))+line("M300 452V250H880V452",4)+rect(260,410,660,4,INK)+"".join(shp(rr(264+i*22,414,8,40,1),WDL,2) for i in range(30))+shp(rr(250,402,680,10,2),WDL,3)
    b+="".join(lattice(x,292,86,92,"step",WDD,"#f0dfae",3.6,7) for x in(330,440,676,786))+shp(rr(552,284,92,168,1),WDD,3.6)+line("M598 284V452",2.6)+"".join(rope(f"M{x} 262V{350}",5,STRAW)+"".join(g(shp("M0 0C9 5 11 26 0 34C-11 26 -9 5 0 0Z",c,2.4),f"translate({x} {268+i*16}) rotate({s*50})") for i in range(6) for s in(-1,1)) for x,c in((540,GAM),(660,CIN)))
    b+="".join(shp(rr(x-9,240,18,222,1),W,3.6)+shp(f"M{x-13} 462h26l-6 14q6 8 -7 18q-13 -10 -7 -18Z",WDL,3) for x in(262,918))+roof(262,250,656,120,70,54,26,"#5a5450",ends="kick",ridge=15)
    b+=put_(410,452,150,garb="dress",top=IND,bottom=CIND,trim=GAM,head="scarf",hc=AZD,h1=(16,-60),h2=(12,-56))+put_(770,452,140,flip=True,garb="dress",top=CIN,bottom=AZD,head="bun")+rect(250,402,680,10,WDL)+line("M250 402H930V412H250Z",3)+"".join(shp(rr(264+i*22,414,8,40,1),WDL,2) for i in range(30))
    b+=shp("M150 500L262 470V452L150 482Z",WDL,3.4)+bamboo(80,520,360,5,4)+bamboo(1010,760,420,5,8)+put_(180,560,120,top=OCH,bottom=IND,head="hat",front=line("M12 -60L10 -100",1.6,WDL))
    return b+lab(600,600,440,790,"吊腳","stilts")+lab(918,480,980,560,"垂柱","hanging post")+lab(720,408,1000,240,"走廊","gallery")+lab(690,670,850,800,"底層養牲口","animals below")+lab(560,160,420,80,"小青瓦頂","small-tile roof")+lab(190,490,120,330,"靠坡入口","entry from the slope")
def wok(x,y,w,h,c=BRKL,win=True):
    r=w*0.36; m=x+w/2; t=y-h; d=f"M{x} {y}V{t+r*0.72}C{x+w*0.1} {t+r*0.7} {m-r*1.02} {t+r*0.5} {m-r} {t}C{m-r} {t-r*1.24} {m+r} {t-r*1.24} {m+r} {t}C{m+r*1.02} {t+r*0.5} {x+w*0.9} {t+r*0.7} {x+w} {t+r*0.72}V{y}Z"; T=d[d.index("V")+1:]
    top=f"M{x-6} {t+r*0.72}C{x+w*0.1} {t+r*0.7} {m-r*1.02} {t+r*0.5} {m-r} {t}C{m-r} {t-r*1.24} {m+r} {t-r*1.24} {m+r} {t}C{m+r*1.02} {t+r*0.5} {x+w*0.9} {t+r*0.7} {x+w+6} {t+r*0.72}"
    return shp(d,c,4)+clip(d,brick(x,t-r,w,h+r,34,13,c,int(x)%9+2,1.3,0.45))+line(top,46,INK)+line(top,39,"#2c3338")+line(top,25,SH)+line(top,15,"#4b565b")+(shp(rr(m-15,t+h*0.24,30,38,1),"#3a332e",3.4)+line(f"M{m-22} {t+h*0.24-6}h44",6) if win else "")
def h_wok():
    b=sky(W0,560,[(0,"#8fc3cf",1),(1,"#f4ecd0",1)])+cloud(230,90,0.5,WH,INK,2.4)+cloud(860,120,0.6,WH,INK,2.4)+leafy(80,560,330,7,"#5e9478")+leafy(1010,560,360,3,"#5e9478")+rect(0,640,W0,260,"#cfc3a6")+paving(W0,640,H0,"#cfc3a6","#a3967c",6)
    b+=roof(380,310,120,40,0,0,0,TIL,ridge=8)+wok(560,560,190,220,mix(BRKL,INK,0.1))+wok(300,600,230,270,mix(BRKL,INK,0.04))+wok(-30,644,290,320)+shp("M260 644V430H300V600Z","#7d857f",3)
    b+=brick(700,370,400,274,38,15,BRKL,3,1.4,0.45)+path("M700 370H1100V644H700Z","none",INK,4)+roof(700,372,420,80,0,16,2,TIL,ridge=16)+rect(702,372,398,22,"#e9d4a0")+line("M702 394H1100",3)+"".join(sprig(740+i*70,383,0.3,(CIN,AZ,MAL)[i%3]) for i in range(5))+shp("M790 644V430H930V644Z","#c3b8a2",4)+door(806,446,108,198,WDD,True,"#c3b8a2")+"".join(shp(rr(806+i*0,470+i*26,108,7,3),WDL,2.4) for i in range(6))+signb(860,404,120,30,"光裕堂")+lantern(766,420,0.5,CIN,False)+lantern(954,420,0.5,CIN,False)+shp(rr(1000,470,54,60,1),MALD,3.4)+lattice(1000,470,54,60,"diamond",MALD,"#a9c6a4",3,5,cell=16)
    b+=shp("M770 644H950L970 664H750Z","#d9d2c0",3.4)+put_(400,800,190,garb="robe",top="#5b6f8c",head="fang",beard=True,wide=True)+kid(490,810,120,flip=True,top=GAM,bottom=CIN,h1=(18,-90))+put_(1000,780,176,flip=True,garb="dress",top=MAL,bottom=IND,head="hat",front=o_("M8 -56h22l-3 16h-16Z",STRAW,0.8))
    return b+lab(115,330,240,180,"鑊耳牆","wok-handle gable")+lab(545,590,620,730,"冷巷","shaded lane")+lab(1010,384,900,220,"灰塑彩繪","painted plaster band")+lab(860,560,850,800,"趟櫳門","sliding bar gate")+lab(60,560,130,730,"青磚","grey brick")
def h_ger():
    b=sky(W0,560,[(0,"#6fa9c9",1),(1,"#e9f0e2",1)])+cloud(220,110,0.8,WH,INK,2.6)+cloud(840,80,0.6,WH,INK,2.4)+cloud(620,180,0.4,WH,INK,2.2)+path(hills(W0,440,40,5),"#9fb98a",INK,2)+rect(0,500,W0,400,"#a3bb72")+g(grass(W0,380,"#a3bb72","#7f9c55",9,90),"translate(0 500)")
    x,y,w,h=520,720,680,190; L,R_=x-w/2,x+w/2; cr=(x,y-h-190); F_="#f0ead9"
    wall=f"M{L} {y-h}Q{x} {y-h+50} {R_} {y-h}V{y-24}Q{x} {y+34} {L} {y-24}Z"; top=f"M{L-10} {y-h+4}Q{x} {y-h+62} {R_+10} {y-h+4}C{R_-60} {y-h-90} {x+130} {y-h-170} {x+70} {cr[1]}H{x-70}C{x-130} {y-h-170} {L+60} {y-h-90} {L-10} {y-h+4}Z"
    b+=oval(x,y+16,w*0.55,34,"#6b8449",0.5)+shp(wall,F_,4.6)+shp(top,"#f7f2e4",4.6)
    # right half opened: lattice wall and roof poles
    cw=f"M{x+90} 0H1080V872H{x+90}Z"; lat="".join(line(f"M{L-200+i*34} {y+40}l{h+60} {-h-60}M{L-200+i*34} {y-h-20}l{h+60} {h+60}",6.4,INK)+line(f"M{L-200+i*34} {y+40}l{h+60} {-h-60}M{L-200+i*34} {y-h-20}l{h+60} {h+60}",3.4,WDL) for i in range(34))
    b+=clip(cw,shp(wall,"#6b4a38",4.6)+clip(wall,g(square_table(),f"translate({x+120} {y-170}) scale(0.16)")+rect(x+210,y-70,120,40,CIN)+lat)+shp(top,"#5b3f30",4.6)+clip(top,"".join(line(f"M{f(x+(i-14)*5)} {cr[1]}L{f(x+(i-14)*26)} {y-h+44-abs(i-14)*1.8:.0f}",8,INK)+line(f"M{f(x+(i-14)*5)} {cr[1]}L{f(x+(i-14)*26)} {y-h+44-abs(i-14)*1.8:.0f}",4.6,CIN if i%2 else GAM) for i in range(0,40))))+line(f"M{x+90} {y-h-128}Q{x+100} {y-h-40} {x+90} {y-h+46}V{y+4}",5)
    b+=shp(wall,"none",4.6)+shp(top,"none",4.6)+shp(ell(x,cr[1],76,16),CIN,4)+line(f"M{x-76} {cr[1]}C{x-60} {cr[1]-34} {x+60} {cr[1]-34} {x+76} {cr[1]}M{x} {cr[1]-25}V{cr[1]+14}M{x-36} {cr[1]-21}V{cr[1]+12}M{x+36} {cr[1]-21}V{cr[1]+12}",4.6)
    b+="".join(line(f"M{L-4} {y-h+q}Q{x-120} {y-h+50+q} {x+90} {y-h+44+q}",7,INK)+line(f"M{L-4} {y-h+q}Q{x-120} {y-h+50+q} {x+90} {y-h+44+q}",3.6,STRAW) for q in(26,100))+line(f"M{L+90} {y-h-78}L{L+60} {y-20}M{x-140} {y-h-150}L{x-190} {y+2}",3,STRAW)+sprig(L+170,y-h-46,0.7,AZ)+sprig(x-110,y-h-90,0.6,CIN,-20)
    b+=shp(rr(x-62,y-h+34,124,h-14,2),CIND,5)+shp(rr(x-46,y-h+48,92,h-32,1),AZ,4)+line(f"M{x} {y-h+48}V{y+16}",3)+sprig(x-23,y-h+100,0.36,GAM)+sprig(x+23,y-h+100,0.36,GAM)+smoke_(x,cr[1]-24,0.9,SH,0.8)
    b+=g(sheep(),"translate(130 800) scale(1.7)")+g(sheep("#efe3c8"),"translate(220 830) scale(1.8)")+g(sheep(),"translate(60 750) scale(1.3)")+put_(330,840,200,garb="robe",top=IND,trim=CIN,head="hat",hc=OCHD,sash=GAM,h1=(18,-60),h2=(14,-54),back=line("M16 -62L30 -100",1.6,WDL))+put_(880,830,190,flip=True,garb="robe",top=MAL,trim=GAM,head="scarf",hc=CIN,sash=CIN,fem=True,front=o_("M10 -52h20l-4 14h-12Z",WDL,0.9))+em(barrow(),980,690,0.18)
    return b+lab(x,cr[1],760,190,"套腦","crown ring (toono)")+lab(730,430,930,330,"烏尼","roof poles (uni)")+lab(800,620,940,560,"哈那","lattice wall (khana)")+lab(270,440,150,340,"毛氈","felt cover")+lab(520,640,560,800,"木門","wooden door")
def h_tibet():
    b=sky(W0,560,[(0,"#3f86b8",1),(1,"#dcebe8",1)])+"".join(shp("M"+"L".join(f"{x} {y}" for x,y in P)+"Z",c,2.6) for P,c in(([(-20,460),(140,190),(230,290),(360,130),(560,400),(700,250),(820,360),(960,170),(1110,330),(1110,560),(-20,560)],"#a9bcc4"),))+"".join(shp(d,WH,2) for d in("M140 190L186 239L160 250L140 232L112 262L96 264Z","M360 130L420 212L388 206L364 232L336 200L300 208L290 200Z","M960 170L1026 226L990 222L966 250L938 222L910 220Z"))+path(hills(W0,470,40,4),"#b59f6c",INK,2.4)+rect(0,540,W0,360,"#c7ad72")+"".join(rice(40+i*30,600+(i*37%50),0.8,"#c9a24a",i,True) for i in range(6))
    S_="#cdb793"
    def wall(x,y,w,h,t=26,seed=1): d=f"M{x} {y}L{x+t} {y-h}H{x+w-t}L{x+w} {y}Z"; r=rnd(seed); return shp(d,S_,4.6)+clip(d,"".join(shp(blobd,mix(S_,("#8f7a58","#ffffff","#a89070")[i%3],0.35),1.8) for i in range(int(w*h/1500)) for blobd in[ell(x+r.uniform(0,w),y-r.uniform(0,h),r.uniform(12,24),r.uniform(6,11))]))
    def win(x,y,w=54,h=66): return shp(f"M{x-w/2-9} {y-4}H{x+w/2+9}L{x+w/2+19} {y+h+10}H{x-w/2-19}Z","#1f2023",3)+lattice(x-w/2,y+4,w,h-4,"grid",CIND,"#f6e0a4",3.4,5,cell=17)+shp(rr(x-w/2-16,y-22,w+32,20,1),SH,3)+"".join(rect(x-w/2-12+i*(w+24)/6,y-18,(w+24)/12,12,(CIN,AZ,GAM)[i%3]) for i in range(6))
    b+=wall(560,650,390,250,20,5)+wall(170,700,520,390,34,3)+shp("M230 310H630V290H230Z","#8e2a22",4)+shp("M222 292H638V276H222Z",SH,4)+shp("M600 400H930V386H600Z","#8e2a22",4)+shp("M592 388H938V374H592Z",SH,4)
    b+="".join(line(f"M{236+i*13} 276v-22",7,OCHD) for i in range(14))+"".join(line(f"M{236+i*13} 276v-22",3.6,WDL) for i in range(14))+"".join(win(x,350) for x in(300,430,560))+"".join(win(x,480,48,58) for x in(300,430,560))+win(740,440)+win(850,440)+shp(rr(392,576,84,124,1),WDD,4.6)+shp("M374 562H494L484 580H384Z","#1f2023",3.4)+line("M434 578V700",3)+circle(426,644,4,BRASS_L)+circle(442,644,4,BRASS_L)+"".join(shp(rr(x,600,16,34,1),"#1f2023",2.6) for x in(260,560,620))
    b+=line("M300 276V130M900 374V210",7,INK)+line("M300 276V130M900 374V210",3.4,WDL)+path("M300 136Q600 250 900 216",stroke=INK,w=2.4)+"".join(shp(rr(-13,0,26,24,1),(AZ,WH,CIN,MAL,GAM)[i%5],2).replace("<path",f'<path transform="translate({f((1-t)**2*300+2*t*(1-t)*600+t*t*900)} {f((1-t)**2*136+2*t*(1-t)*250+t*t*216)})"',1) for i,t in enumerate([j/20 for j in range(1,20)]))
    b+=put_(760,790,200,flip=True,garb="robe",top="#5a3040",trim=GAM,head="scarf",hc=CIN,fem=True,sash=AZ,front=o_("M8 -56h22l-3 16h-16Z",WDL,0.9))+put_(520,800,196,garb="robe",top="#6d5a42",trim=CIN,head="hat",hc=OCH,sash=CIN)+g(sheep(),"translate(930 790) scale(1.8)")+g(sheep("#efe3c8"),"translate(1010 830) scale(1.7)")+rock(100,760,120,60)+"".join(leafy(x,y,h,x,"#8a9a4a") for x,y,h in((1010,600,220),(70,640,200)))
    return b+lab(210,600,110,470,"石砌收分牆","battered stone wall")+lab(560,284,470,60,"平屋頂","flat roof")+lab(740,470,900,600,"梯形窗框","trapezoid window frame")+lab(434,650,300,810,"底層畜圈","stable at ground level")+lab(640,218,720,120,"經幡","prayer flags")+lab(262,262,130,180,"柴垛","firewood store")
def h_bridge():
    b=sky(W0,560,[(0,"#a9cdd0",1),(0.7,"#e9edd8",1),(1,"#f7efd6",1)])+path(hills(W0,220,100,4,8),"#9dbdb6",INK,2)+fogbank(W0,300,110,WH,0.8,5)+path(hills(W0,330,70,9,7),"#6f9f8c",INK,2.4)+fogbank(W0,400,80,WH,0.6,2)+water(W0,620,260,5,["#eef6ee","#6f9fae","#5b93a3"],70)
    b+=path("M-20 520C60 500 120 510 170 540C210 590 210 760 170 900H-20Z","#8aa98a",INK,3.6)+path("M1110 520C1030 500 960 510 910 540C870 590 870 760 910 900H1110Z","#8aa98a",INK,3.6)+"".join(shp(rr(x,y,w,h_,2),"#b9bab0",3) for x,y,w,h_ in((96,556,96,30),(80,586,116,34),(70,620,130,34),(60,654,140,36),(890,556,96,30),(886,586,116,34),(882,620,130,34),(880,654,140,36)))
    Z=[(150,610),(400,452),(680,452),(930,610)]; A=[(178,640),(290,540),(440,484),(640,484),(790,540),(902,640)]
    b+="".join(beam(f"M{x} 520V468",13,WDD) for x in(250,330,420,540,660,750,830))+"".join(beam(f"M{p[0]} {p[1]}L{q[0]} {q[1]}",26,WD) for p,q in zip(Z,Z[1:]))+"".join(beam(f"M{p[0]} {p[1]}L{q[0]} {q[1]}",22,"#a9744a") for p,q in zip(A,A[1:]))+"".join(shp(rr(x-15,y-15,30,30,3),WDD,3.6)+circle(x,y,7,WDL,1,f'stroke="{INK}" stroke-width="2"') for x,y in Z[1:3]+A[1:5])
    b+=gallery(90,990,436,170,n=11)+roof(90,268,900,74,20,34,10,TIL)+roof(420,196,240,66,22,28,16,TIL,ends="kick",ridge=12)+rect(438,196,204,34,"#6b4a38")+line("M438 196V230H642V196",3.6)+signb(540,200,100,28,"安濟")+shp(rr(480,330,120,106,1),"#6b2f2a",4)+rect(494,344,92,70,"#e9b45a")+put_(540,416,70,garb="robe",top=CIN,head="futou",beard=True,seat=False,wide=True)+"".join(line(f"M{x} 420v-16",2.6,CIN)+circle(x,402,3,GAM) for x in(504,516,564,576))
    b+=put_(230,432,130,top=OCH,bottom=IND,head="hat",front=pole(basket(22,18,24),basket(22,18,24)))+put_(740,432,130,flip=True,garb="dress",top=MAL,bottom=CIND,head="bun")+put_(840,432,128,garb="robe",top=IND,head="topknot",beard=True)+put_(360,432,124,garb="dress",top=CIN,bottom=AZD,head="scarf",hc=OCH,hip=(-4,-34),seat=True,p1=(16,0),p2=(12,0))+"".join(line(f"M{f(90+i*13)} 402V436",3.4,WD) for i in range(int(900/13)))+shp(rr(80,394,920,9,1),WD,3.4)
    b+=pine(60,540,320,5)+willow(1030,560,300,8)+put_(506,798,150,flip=True,top=IND,bottom=HEMP,head="hat",cape=True,h1=(16,-72),h2=(18,-50))+em(sampan(),440,757,0.27)
    return b+lab(290,540,190,720,"編木拱","woven timber arch")+lab(540,350,790,130,"神龕","shrine")+lab(900,420,960,330,"木欄長凳","rail and bench")+lab(260,240,250,150,"廊屋","gallery roof")+lab(940,636,850,760,"石砌橋台","stone abutment")
def h_shop():
    b=sky(W0,400,[(0,"#a9cdd0",1),(1,"#f7efd6",1)])+cloud(860,80,0.5,WH,INK,2.4)
    b+=shop(-150,650,300,380,70,TIL,"#d9c7a1")+shop(930,650,300,360,70,TIL,"#d9c7a1",win="diamond")
    x,w,y=190,700,650; b+=rect(x,190,w,y-190,"#e3cfa4")+line(f"M{x} {y}V190H{x+w}V{y}",4)+roof(x,190,w,96,24,40,14,TIL,ends="kick",ridge=17)+"".join(lattice(x+24+i*112,216,96,118,("step","lantern")[i%2],WD,"#f8ecc6",4,8,seed=i) for i in range(6))+shp(rr(x-14,350,w+28,12,2),WD,3.6)+"".join(line(f"M{x-6+i*18} 362V384",4,WD) for i in range(40))+roof(x,390,w,44,4,38,6,TIL,ridge=9)
    b+=rect(x+8,392,w-16,y-392,"#4a352a")+wood(x+150,430,250,8,WDL,0,3)+wood(x+150,484,250,8,WDL,0,3)+"".join(em(vase(),x+170+i*40,408,0.055) for i in range(6))+"".join(em(teapot(),x+174+i*52,462,0.052) for i in range(5))+wood(x+130,560,300,90,WD,1,4)+em(abacus(),x+200,540,0.09)+em(blue_white(),x+300,540,0.055)+em(blue_white(),x+350,540,0.055)
    b+="".join(shp(rr(x+456+i*36,404,34,y-404,1),mix(WD,INK,0.06*(i%2)),3.4)+circle(x+473+i*36,540,3,INK) for i in range(3))+"".join(g(shp(rr(0,0,34,236,1),WD,3.4),f"translate({x+w-104+i*22} {y-226}) rotate({3+i})") for i in range(3))+"".join(col_(q,380,y+2,22,CIND) for q in(x+10,x+142,x+444,x+w-10))+signb(x+w/2,352,230,56,"和順號")+banner(x-30,250,56,200,"童叟無欺",CIN)+banner(x+w+34,250,56,200,"貨真價實",AZD)
    b+=put_(x+392,y-4,220,flip=True,garb="robe",top=IND,head="cloth",hc=AZD,h1=(16,-60),h2=(12,-54),apron=SH)+paving(W0,650,H0,"#d9ccb0","#a3967c",3)+shp(f"M{x-10} 650H{x+w+10}L{x+w+26} 668H{x-26}Z","#c3c4ba",3.4)
    b+=put_(430,800,240,garb="dress",top="#d98a78",bottom=MALD,head="bun",h1=(20,-58),h2=(14,-54),front=o_("M10 -54h20l-3 14h-14Z",STRAW,0.9))+kid(510,806,160,top=AZ,bottom=OCH)+em(sedan(),840,752,0.2)+put_(740,812,196,top=GAM,bottom=IND,head="hat",h1=(22,-52))+put_(946,812,196,top=GAM,bottom=IND,head="hat",h1=(-18,-52),h2=(-16,-50))
    return b+lab(330,270,200,90,"樓上住家","home upstairs")+lab(440,382,560,70,"匾額","name board")+lab(690,520,900,560,"排門板","removable shutters")+lab(352,602,150,760,"櫃檯","counter")+lab(160,420,90,560,"幌子","shop banner")
NUM="一二三四五六七八九十"; num=lambda i: NUM[i] if i<10 else "十"+NUM[i-10]
HOUSES=[  # key, zh, en, region zh, region en, materials, fn, band colour
("siheyuan","四合院","Courtyard house","北京及華北","Beijing and the north",("木","磚"),h_siheyuan,BRKD),
("yaodong","地坑院窯洞","Sunken cave courtyard","豫西、晉南、陝北、隴東","loess plateau",("土","磚"),h_yaodong,OCH),
("huizhou","徽州民居","Huizhou house","皖南、贛東北","southern Anhui, northeastern Jiangxi",("木","磚","灰"),h_huizhou,TILD),
("yikeyin","一顆印","Seal-shaped house","雲南昆明一帶","around Kunming, Yunnan",("土","木"),h_seal,OCHD),
("canal-town","江南水鄉","Canal-town houses","江浙太湖流域","lower Yangzi, Lake Tai",("木","磚","石"),h_canal,AZ),
("tulou","圓土樓","Round earth building","閩西、閩南","western and southern Fujian",("土","木"),h_tulou,OCH),
("diaojiaolou","吊腳樓","Stilt house","湘鄂渝黔桂山區","hills of the southwest",("木","竹"),h_stilt,MALD),
("wok-ear","鑊耳屋","Wok-ear house","廣東珠江三角洲","Pearl River Delta, Guangdong",("磚","木"),h_wok,"#4b565b"),
("ger","蒙古包","Mongol ger","北方草原","northern grasslands",("木","氈"),h_ger,AZD),
("diaofang","藏式碉房","Tibetan stone house","青藏高原及川西","Tibetan plateau, western Sichuan",("石","木"),h_tibet,CIND),
("covered-bridge","木拱廊橋","Timber-arch covered bridge","浙南、閩東北","southern Zhejiang, northeastern Fujian",("木","石"),h_bridge,WDD),
("shophouse","臨街店鋪","Street shop with home above","南北市鎮","market towns",("木","磚"),h_shop,CIND)]
def house_card(i,body=None):
    k,t,te,rz,re_,mt,fn,ac=HOUSES[i]; n=num(i); b=rect(0,0,1200,1200,PAPER)+speckle(1200,1200,i*5+31,170,["#8a6b3c","#5d4527"],(0.8,2.6),(0.06,0.24))+line("M24 24H1176V1176H24Z",5)+line("M36 36H1164V1164H36Z",2)
    b+=g(clip(f"M0 0H{W0}V{H0}H0Z",body or fn()),"translate(60 60)")+line(f"M60 60H{60+W0}V{60+H0}H60Z",6)+keyband(60,948,1080,30,ac,PAPER)+line("M60 948H1140V978H60Z",3.5)
    b+=g(shp("M-44 -42C-20 -46 20 -45 44 -43C46 -20 45 20 43 44C20 46 -20 45 -44 43C-46 20 -45 -20 -44 -42Z",CIN,0.1,CIN)+line("M-37 -36H37V37H-37Z",2.6,PAPER)+(text(n,"ming",56,0,20,PAPER) if len(n)==1 else text(n[0],"ming",34,0,-2,PAPER)+text(n[1],"ming",34,0,31,PAPER)),"translate(122 1072) scale(1.06)")
    b+="".join(circle(1096-j*62,1072,27,PAPER,1,f'stroke="{INK}" stroke-width="3.4"')+circle(1096-j*62,1072,22,"none",1,f'stroke="{ac}" stroke-width="1.6"')+text(c,"kai",30,1096-j*62,1083,ac) for j,c in enumerate(reversed(mt)))
    return b+text(t,"ming",74,560 if len(mt)>2 else 580,1062,INK,0.1,maxw=600)+text(te,"felli",34,560 if len(mt)>2 else 580,1112,ac,0.01,maxw=660)+text(rz,"mingr",25,560 if len(mt)>2 else 580,1150,INK,0.06,maxw=660)
def keyband(x,y,w,h,c,fg):                                                                                        # squared spirals, the "thunder pattern"
    n=round(w/(h*1.3)); s=w/n; q=h/30; return rect(x,y,w,h,c)+"".join(line(f"M{f(x+i*s+s*0.1)} {f(y+h*0.82)}H{f(x+i*s+s*0.86)}V{f(y+h*0.2)}H{f(x+i*s+s*0.26)}V{f(y+h*0.62)}H{f(x+i*s+s*0.64)}V{f(y+h*0.42)}H{f(x+i*s+s*0.44)}",2.2*q,fg) for i in range(n))
