"""Original SVG artwork for economics and finance: elements, login backgrounds and animated loops.
Deterministic. Shares themes and drawing helpers with aigeo_kit.py. Writes assets/finance_kit/."""
import math, random, json, os, csv, shutil, collections
from aigeo_kit import TH, TAU, A, f, line, circ, poly, path, rect, mix, svg, backdrop, place, turning
W="wisdom-and-learning"; I="innovation-and-curiosity"; E="excellence-and-achievement"; C="craftsmanship-and-quality"; S="trust-and-stability"
D="dialogue-and-collaboration"; T="teamwork-and-community"; G="growth-and-renewal"; X="transformation-and-change"; L="leadership-and-vision"
R="risk-awareness-and-resilience"; N="integrity-and-ethics"; H="heritage-and-tradition"; Y="resilience-and-endurance"
SERIF="Georgia,'Times New Roman',serif"
def txt(x,y,s,size,col,op=1,anchor="middle"): return f'<text x="{f(x)}" y="{f(y)}" font-family="{SERIF}" font-size="{size}" font-weight="700" text-anchor="{anchor}" fill="{col}" fill-opacity="{op}">{s}</text>'
def axes(t,x=130,y=860,w=760,h=720): return path([(x,y-h),(x,y),(x+w,y)],t["fg"],5)+poly([(x-11,y-h+4),(x+11,y-h+4),(x,y-h-20)],t["fg"])+poly([(x+w-4,y-11),(x+w-4,y+11),(x+w+20,y)],t["fg"])
def grid(t,x=130,y=860,w=760,h=720,n=6): return "".join(line((x,y-h*i/n),(x+w,y-h*i/n),t["dim"],2,0.45) for i in range(1,n+1))
def arrow(p,q,col,w=6,op=1):
    a=math.atan2(q[1]-p[1],q[0]-p[0]); e=(q[0]-20*math.cos(a),q[1]-20*math.sin(a))
    return line(p,e,col,w,op)+poly([q]+[(q[0]-32*math.cos(a+s),q[1]-32*math.sin(a+s)) for s in (0.45,-0.45)],col,op=op)
def arc(cx,cy,r,a0,a1,n=60): return [(cx+r*math.cos(a0+(a1-a0)*i/n),cy+r*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
def wedge(cx,cy,r0,r1,a0,a1,col,edge): return poly(arc(cx,cy,r1,a0,a1)+arc(cx,cy,r0,a1,a0),col,edge,3)
# ---------------- markets ----------------
def ohlc(n=22,seed=8,drift=0.9):
    r=random.Random(seed); p=100; out=[]
    for _ in range(n):
        o=p; c=o+r.gauss(drift,3.4); out.append((o,max(o,c)+abs(r.gauss(0,1.7)),min(o,c)-abs(r.gauss(0,1.7)),c)); p=c
    return out
def candle_geom(Q,x0=150,x1=880,y0=840,y1=190):
    lo=min(q[2] for q in Q); hi=max(q[1] for q in Q); Yy=lambda v:y0-(v-lo)/(hi-lo)*(y0-y1); s=(x1-x0)/len(Q)
    return [(x0+s*(i+.5),*(Yy(v) for v in q),s) for i,q in enumerate(Q)]
def candle(g,t):
    x,o,h,l,c,s=g; col=t["a"] if c<=o else t["c"]
    return line((x,h),(x,l),col,3)+rect(x-s*.32,min(o,c),s*.64,max(4,abs(c-o)),col,rx=3)
def candles(t):
    Q=ohlc(); P=candle_geom(Q); ma=[(P[i][0],sum(P[j][4] for j in range(i-4,i+1))/5) for i in range(4,len(P))]
    return grid(t)+"".join(candle(g,t) for g in P)+path(ma,t["b"],6)
def downturn(t):
    P=candle_geom(ohlc(22,14,-1.6)); return grid(t)+"".join(candle(g,t) for g in P)
def depth(t):
    r=random.Random(4); b=[0];a=[0]
    for _ in range(16): b.append(b[-1]+r.uniform(8,42)); a.append(a[-1]+r.uniform(8,42))
    m=max(b[-1],a[-1]); s=370/16
    def side(v,d):
        P=[(500+d*8,860)]
        for i in range(16): P+=[(500+d*(8+i*s),860-v[i+1]/m*640),(500+d*(8+(i+1)*s),860-v[i+1]/m*640)]
        return P+[(P[-1][0],860)]
    out=grid(t)
    for v,d,c in ((b,-1,t["a"]),(a,1,t["c"])): P=side(v,d); out+=poly(P,c,op=.28)+path(P[1:-1],c,6)
    return out+line((500,200),(500,860),t["fg"],3,.7,'stroke-dasharray="10 12"')+line((110,860),(890,860),t["fg"],4)
def tickerrow(y,cells,t,x=0):
    out=""
    for s,up in cells:
        out+=txt(x+10,y+15,s,44,t["fg"],anchor="start")+poly([(x+175,y+12),(x+215,y+12),(x+195,y-22)] if up else [(x+175,y-20),(x+215,y-20),(x+195,y+14)],t["a"] if up else t["c"]); x+=260
    return out
def tapecells(k): 
    r=random.Random(k); return [("".join(r.choice("ABCDEFGHKLMNPRSTVXZ") for _ in range(4)),r.random()<.58) for _ in range(8)]
def ticker(t):
    out='<defs><clipPath id="tc"><rect x="60" y="0" width="880" height="1000"/></clipPath></defs>'
    for i in range(6): y=190+i*125; out+=rect(60,y-52,880,100,mix(t["bg"],t["b"],.22),t["dim"],2,rx=12)+f'<g clip-path="url(#tc)">{tickerrow(y,tapecells(i),t,70-i*55)}</g>'
    return out
def bull(t):  # geometric bull head
    c1,c2,c3=t["a"],mix(t["a"],"#000000",.3),mix(t["a"],"#000000",.55)
    out=""
    for s in (-1,1):
        X=lambda P:[(500+s*x,y) for x,y in P]
        out+=path(X([(130,330),(235,335),(320,285),(360,195),(345,120)]),t["fg"],44)+poly(X([(150,370),(330,355),(270,445),(160,440)]),c3)
        out+=poly(X([(0,290),(150,320),(170,440),(0,470)]),c1)+poly(X([(170,440),(0,470),(0,640),(110,680)]),c2)+poly(X([(110,680),(0,640),(0,850),(95,815),(130,745)]),c3)
        out+=poly(X([(70,470),(135,445),(120,490)]),t["bg"] if t is not TH["paper"] else t["fg"])+circ((500+s*58,765),17,t["fg"])
    return out+circ((500,845),46,"none",t["c"],14)
def bear(t):
    c1,c2,c3=t["c"],mix(t["c"],"#000000",.3),mix(t["c"],"#000000",.55); out=""
    for s in (-1,1):
        X=lambda P:[(500+s*x,y) for x,y in P]
        out+=circ((500+s*215,265),95,c2)+circ((500+s*215,265),50,c3)
        out+=poly(X([(0,215),(190,240),(290,420),(150,470),(0,430)]),c1)+poly(X([(290,420),(150,470),(130,640),(210,690),(300,560)]),c2)+poly(X([(0,430),(150,470),(130,640),(0,600)]),c1)
        out+=poly(X([(130,640),(0,600),(0,840),(120,800),(210,690)]),c3)+circ((500+s*130,470),22,t["fg"])
    return out+poly([(430,635),(570,635),(535,700),(500,720),(465,700)],t["fg"])+path([(500,720),(500,765)],t["fg"],8)+path([(430,785),(500,765),(570,785)],t["fg"],8)
# ---------------- economics ----------------
def supply(t):
    q=[i/60 for i in range(61)]; sx=lambda v:170+v*680
    dem=[(sx(v),820-600*(1-v)**1.6) for v in q]; sup=[(sx(v),820-600*v**1.6) for v in q]; e=(sx(.5),820-600*.5**1.6)
    return axes(t)+line(e,(e[0],860),t["fg"],3,.7,'stroke-dasharray="10 12"')+line(e,(130,e[1]),t["fg"],3,.7,'stroke-dasharray="10 12"')+path(dem,t["a"],10)+path(sup,t["c"],10)+circ(e,20,t["fg"],t["b"],8)
def lorenz(t):
    P=[(150+700*i/60,850-700*(i/60)**2.6) for i in range(61)]
    return rect(150,150,700,700,"none",t["dim"],3)+poly(P,t["b"],op=.4)+line((150,850),(850,150),t["fg"],5)+path(P,t["a"],10)
def cycle(t):
    y=lambda x:760-(x-110)*.55-120*math.sin((x-110)/780*TAU*2); P=[(x,y(x)) for x in range(110,891,6)]
    out=line((110,760),(890,331),t["fg"],4,.6,'stroke-dasharray="14 14"')+path(P,t["a"],12)
    for k,c in ((.25,t["c"]),(.75,t["b"]),(1.25,t["c"]),(1.75,t["b"])):
        x=110+780*k/2; out+=circ((x,y(x)),17,c,t["fg"],4)
    return axes(t,90,900,810,760)+out
def flow(t):  # households and firms: two opposed loops
    out=""
    for r,c,d in ((330,t["a"],1),(255,t["c"],-1)):
        for a in ((-math.pi+.34,-.34),(.34,math.pi-.34)):
            a0,a1=a if d>0 else a[::-1]; P=arc(500,500,r,a0,a1); out+=path(P[:-3],c,12)+arrow(P[-5],P[-1],c,12)
    for x,k in ((190,0),(810,1)):
        out+=rect(x-120,400,240,200,mix(t["bg"],t["b"],.45),t["fg"],6,rx=26)
        out+=(poly([(x-70,500),(x,430),(x+70,500)],t["fg"])+rect(x-50,500,100,65,t["fg"]) if k==0 else rect(x-65,470,130,95,t["fg"])+rect(x+25,428,26,50,t["fg"])+poly([(x-65,472),(x-65,440),(x-22,472),(x-22,440),(x+20,472)],t["fg"]))
    return out
def isbars(t):  # quarterly columns with trend
    v=[.28,.34,.31,.42,.5,.47,.6,.72,.86]; out=axes(t)
    for i,h in enumerate(v): out+=rect(165+i*78,860-h*650,54,h*650,mix(t["b"],t["a"],i/8),rx=6)
    return out+path([(192+i*78,860-h*650-45) for i,h in enumerate(v)],t["c"],8)+"".join(circ((192+i*78,860-h*650-45),11,t["fg"]) for i,h in enumerate(v))
def inflation(t):  # the same basket, more coins
    out=""
    for i in range(4):
        x=170+i*220; n=(2,4,7,11)[i]
        out+="".join(coinflat(x,860-k*46,82,t) for k in range(n))
    return out
def tradeglobe(t):
    out=circ((500,500),370,mix(t["bg"],t["b"],.25),t["dim"],4)
    for k in range(1,6): x=370*math.cos(math.pi*k/6); out+=f'<ellipse cx="500" cy="500" rx="{f(abs(x))}" ry="370" fill="none" stroke="{t["dim"]}" stroke-width="2"/>'
    for k in range(1,6): y=370*math.cos(math.pi*k/6); r=370*math.sin(math.pi*k/6); out+=line((500-r,500+y),(500+r,500+y),t["dim"],2)
    H=[(270,380),(430,260),(640,300),(760,480),(600,560),(400,610),(520,770),(690,700)]
    for i,j,c in ((0,1,"a"),(1,2,"a"),(2,3,"c"),(0,5,"c"),(5,6,"a"),(6,7,"c"),(4,3,"a"),(1,4,"c"),(4,7,"a"),(0,4,"a")):
        p,q=H[i],H[j]; m=((p[0]+q[0])/2,(p[1]+q[1])/2-math.hypot(p[0]-q[0],p[1]-q[1])*.3)
        out+=f'<path d="M{p[0]} {p[1]} Q{f(m[0])} {f(m[1])} {q[0]} {q[1]}" fill="none" stroke="{t[c]}" stroke-width="5"/>'
    return out+"".join(circ(p,15,t["fg"],t["b"],6) for p in H)
# ---------------- money ----------------
def coinflat(x,y,r,t): 
    e=mix(t["c"],"#000000",.35); ry=r*.3
    return f'<path d="M{f(x-r)} {f(y)} v34 a{f(r)} {f(ry)} 0 0 0 {f(2*r)} 0 v-34" fill="{e}" stroke="{t["fg"]}" stroke-width="3"/><ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(r)}" ry="{f(ry)}" fill="{t["c"]}" stroke="{t["fg"]}" stroke-width="3"/><ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(r*.7)}" ry="{f(ry*.7)}" fill="none" stroke="{e}" stroke-width="3"/>'
def stacks(t): return "".join(coinflat(200+i*200,850-k*50,92,t) for i,n in enumerate((3,6,9,13)) for k in range(n))
def coin(t,sym="$"):
    out=circ((500,500),370,mix(t["c"],"#000000",.35))+circ((500,500),350,t["c"],t["fg"],6)+circ((500,500),285,"none",mix(t["c"],"#000000",.35),8)
    out+="".join(line((500+352*math.cos(a),500+352*math.sin(a)),(500+368*math.cos(a),500+368*math.sin(a)),t["fg"],4,.7) for a in (TAU*i/90 for i in range(90)))
    return out+txt(500,640,sym,400,mix(t["c"],"#000000",.6))
def currencies(t):
    out=""
    for (x,y),s,c in (((310,310),"$","a"),((690,310),"€","c"),((310,690),"£","b"),((690,690),"¥","a")):
        out+=circ((x,y),165,mix(t["bg"],t[c],.3),t[c],10)+circ((x,y),138,"none",t[c],3)+txt(x,y+66,s,190,t["fg"])
    return out
def rosette(t,cx=500,cy=500,k=1.0):  # bank-note guilloche
    out=""
    for j,(R0,A0,n,c) in enumerate(((330,58,12,"a"),(230,62,9,"b"),(125,52,8,"c"))):
        for ph in range(6): out+=path([(cx+k*(R0+A0*math.sin(n*a+TAU*ph/6))*math.cos(a),cy+k*(R0+A0*math.sin(n*a+TAU*ph/6))*math.sin(a)) for a in (TAU*i/360 for i in range(360))],t[c],2.4,.9,True)
    return out
def banknote(t):
    out=rect(60,270,880,460,mix(t["bg"],t["b"],.2),t["a"],8,rx=18)+rect(88,298,824,404,"none",t["a"],3)
    for j in range(7): out+=path([(100+800*i/160,500+(150-j*18)*math.sin(i/160*TAU*3+j*.35)) for i in range(161)],t["b"],2,.6)
    out+=circ((500,500),165,mix(t["bg"],t["b"],.2))+rosette(t,500,500,.42)
    for x,y in ((165,380),(835,380),(165,665),(835,665)): out+=txt(x,y,"100",72,t["fg"])
    return out
def percent(t): return path([(745,190),(255,810)],t["fg"],54)+circ((310,310),125,"none",t["a"],54)+circ((690,690),125,"none",t["c"],54)
# ---------------- banking ----------------
def temple(t):
    out=poly([(110,360),(500,140),(890,360)],t["b"],t["fg"],6)+circ((500,280),42,t["c"],t["fg"],5)+rect(110,360,780,46,t["fg"])
    for i in range(6):
        x=160+i*124; out+=rect(x-10,406,80,26,t["a"])+rect(x,432,60,320,mix(t["bg"],t["a"],.75))+"".join(line((x+15*k,440),(x+15*k,745),t["fg"],2,.5) for k in (1,2,3))+rect(x-10,752,80,26,t["a"])
    return out+rect(110,778,780,34,t["fg"])+rect(80,812,840,34,mix(t["fg"],t["bg"],.25))+rect(50,846,900,34,mix(t["fg"],t["bg"],.45))
def vault(t):
    out=circ((500,500),390,mix(t["bg"],t["b"],.5),t["fg"],8)+circ((500,500),330,mix(t["bg"],t["b"],.25),t["a"],10)
    for i in range(12): a=TAU*i/12; out+=circ((500+360*math.cos(a),500+360*math.sin(a)),13,t["fg"])
    for i in range(8): a=TAU*i/8; out+=line((500+215*math.cos(a),500+215*math.sin(a)),(500+305*math.cos(a),500+305*math.sin(a)),t["b"],26)
    out+=circ((500,500),200,"none",t["fg"],5)
    for i in range(5): a=TAU*i/5-math.pi/2; p=(500+165*math.cos(a),500+165*math.sin(a)); out+=line((500,500),p,t["c"],22)+circ(p,27,t["c"],t["fg"],5)
    return out+circ((500,500),58,t["c"],t["fg"],6)
def piggy(t):
    c=t["c"]; dk=mix(c,"#000000",.3); out="".join(rect(x,700,72,130,dk,rx=18) for x in (320,400,575,655))
    out+=f'<path d="M800 520 q70 -10 60 -70 q-10 -40 -45 -20" fill="none" stroke="{dk}" stroke-width="16" stroke-linecap="round"/><ellipse cx="520" cy="560" rx="300" ry="205" fill="{c}" stroke="{t["fg"]}" stroke-width="6"/>'
    out+=poly([(300,400),(340,285),(425,375)],dk,t["fg"],5)+rect(185,520,90,130,dk,t["fg"],5,rx=30)+circ((215,570),9,t["fg"])+circ((215,605),9,t["fg"])+circ((345,500),17,t["fg"])
    return out+rect(500,368,150,18,mix(c,"#000000",.65),rx=9)+circ((575,235),78,t["a"],t["fg"],6)+circ((575,235),54,"none",t["fg"],4)
def card(t):
    g=f'<g transform="rotate(-10 500 500)">'+rect(170,270,700,440,mix(t["bg"],t["fg"],.25),"none",rx=42)+rect(130,300,700,440,t["b"],t["fg"],6,rx=42)
    g+=path([(135,600),(330,520),(560,590),(825,430)],t["a"],10,.8)+path([(135,660),(330,580),(560,650),(825,490)],t["a"],5,.6)
    g+=rect(195,400,105,80,t["c"],t["fg"],4,rx=12)+line((247,400),(247,480),t["fg"],3)+line((195,440),(300,440),t["fg"],3)
    for k in range(4): g+="".join(circ((210+k*145+j*26,560),8,t["fg"]) for j in range(4))
    return g+"".join(path(arc(655,650,r,-.75,.75),t["c"],9) for r in (30,58,86))+"</g>"
def compound(t):
    s=[(1.09**k-1)/(1.09**30-1) for k in range(31)]; X0=lambda k:150+k*24; Yc=lambda v:850-v*660
    P=[(X0(k),Yc(s[k])) for k in range(31)]; lin=[(X0(k),Yc(.09*k/(1.09**30-1))) for k in range(31)]
    return axes(t)+poly(lin+P[::-1],t["a"],op=.25)+path(lin,t["b"],7)+path(P,t["a"],12)+circ(P[-1],18,t["c"],t["fg"],5)
# ---------------- investing and risk ----------------
def donut(t):
    v=[.34,.24,.18,.14,.10]; a=-math.pi/2; out=""
    for i,x in enumerate(v): out+=wedge(500,500,205 if i else 215,370 if i else 395,a+.015,a+x*TAU-.015,(t["a"],t["b"],t["c"],mix(t["a"],t["b"],.5),mix(t["b"],t["c"],.5))[i],"none"); a+=x*TAU
    return out+circ((500,500),165,"none",t["fg"],3,.6)
def treemap(t):
    r=random.Random(5); out=""
    def split(x,y,w,h,d):
        nonlocal out
        if d==0 or w*h<11000: out+=rect(x+4,y+4,w-8,h-8,mix(r.choice([t["a"],t["a"],t["c"]]),t["bg"],r.uniform(.05,.6)),rx=8); return
        k=r.uniform(.35,.65)
        if w>h: split(x,y,w*k,h,d-1); split(x+w*k,y,w*(1-k),h,d-1)
        else: split(x,y,w,h*k,d-1); split(x,y+h*k,w,h*(1-k),d-1)
    split(110,170,780,660,5); return out
def bell(t):
    g=lambda z:math.exp(-z*z/2); P=[(500+z*120,820-g(z)*600) for z in (-3.2+6.4*i/120 for i in range(121))]; z5=-1.645
    tail=[p for p in P if p[0]<=500+z5*120]+[(500+z5*120,820-g(z5)*600)]
    out=poly(P+[(P[-1][0],820),(P[0][0],820)],t["b"],op=.25)+poly(tail+[(tail[-1][0],820),(P[0][0],820)],t["c"],op=.95)
    return out+path(P,t["a"],10)+line((500+z5*120,820),(500+z5*120,420),t["fg"],4,1,'stroke-dasharray="12 12"')+line((100,820),(900,820),t["fg"],5)
def mcpaths(n=26,seed=12):
    r=random.Random(seed); out=[]
    for _ in range(n):
        v=0; P=[(130,620)]
        for k in range(1,61): v+=.02+r.gauss(0,.13)*.55; P.append((130+k*12.6,620-v*135))
        out.append([(x,y) for x,y in P])
    return out
def montecarlo(t):
    P=mcpaths(); med=[(P[0][k][0],sorted(p[k][1] for p in P)[13]) for k in range(61)]
    return axes(t)+"".join(path(p,(t["a"],t["b"],t["c"])[i%3],2.6,.5) for i,p in enumerate(P))+path(med,t["fg"],9)
def frontier(t):
    mu=lambda y:300+((y-560)/260)**2*300; F=[(mu(y),y) for y in range(230,861,10)]; r=random.Random(9); out=axes(t)
    for _ in range(80):
        y=r.uniform(290,800); x=mu(y)+r.uniform(25,330)
        if x<870: out+=circ((x,y),8,t["b"],op=.8)
    up=[p for p in F if p[1]<=560]; dn=[p for p in F if p[1]>=560]
    # tangent from the risk-free point (130,680): slope match on x=300+300((y-560)/260)^2
    k=300/260**2; best=min((abs((300+k*(y-560)**2-130)-(y-680)*2*k*(y-560)),y) for y in (230+j*.5 for j in range(620)))[1]
    p=(mu(best),best); s=(880-130)/(p[0]-130); q=(880,680+(p[1]-680)*s)
    if q[1]<150: s=(150-680)/(p[1]-680); q=(130+(p[0]-130)*s,150)
    return out+path(dn,t["a"],5,.45)+path(up,t["a"],11)+line((130,680),q,t["c"],6)+circ(p,18,t["fg"],t["c"],7)
def payoff(t): 
    return axes(t,130,860)+line((130,560),(880,560),t["dim"],4)+poly([(130,560),(590,560),(500,650),(130,650)],t["c"],op=.3)+poly([(590,560),(850,300),(850,560)],t["a"],op=.3)+path([(130,650),(500,650),(850,300)],t["a"],12)+line((500,560),(500,860),t["fg"],3,.7,'stroke-dasharray="10 12"')+circ((590,560),16,t["fg"],t["b"],6)
def yieldcurve(t):
    out=grid(t)+axes(t)
    ys=lambda a,b:[(150+710*u,840-(a+(b-a)*(1-math.exp(-3.2*u)))*640) for u in (i/50 for i in range(51))]
    for a,b,c,w in ((.18,.86,"a",12),(.55,.60,"b",7),(.80,.38,"c",7)): out+=path(ys(a,b),t[c],w)
    return out+"".join(circ((150+710*u,840-(.18+.68*(1-math.exp(-3.2*u)))*640),12,t["fg"]) for u in (0,.12,.25,.5,.75,1))
def heat(t):
    r=random.Random(3); n=8; V=[[r.gauss(0,1) for _ in range(4)] for _ in range(n)]; s=86; o=500-n*s/2; out=""
    for i in range(n):
        for j in range(n):
            c=sum(a*b for a,b in zip(V[i],V[j]))/math.sqrt(sum(a*a for a in V[i])*sum(b*b for b in V[j]))
            out+=rect(o+j*s+3,o+i*s+3,s-6,s-6,mix(mix(t["bg"],t["fg"],.15),t["a"] if c>0 else t["c"],abs(c)),rx=8)
    return out
def umbrella(t):
    r=random.Random(2); out="".join(line((x,y),(x-16,y+46),t["b"],6,.8) for x,y in ((r.uniform(90,910),r.uniform(90,330)) for _ in range(34)) if math.hypot(x-500,y-560)>400)
    cols=(t["a"],t["c"],t["a"],t["c"]); xs=(-360,-180,0,180,360)
    for i in range(4): a,b=xs[i],xs[i+1]; out+=f'<path d="M500 200 Q{f(500+a*1.0)} 260 {500+a} 560 Q{500+(a+b)/2:.0f} 500 {500+b} 560 Q{f(500+b*1.0)} 260 500 200Z" fill="{cols[i]}" stroke="{t["fg"]}" stroke-width="5" stroke-linejoin="round"/>'
    out+=f'<path d="M500 160 V200 M500 530 V790 q0 60 -55 60 q-55 0 -55 -55" fill="none" stroke="{t["fg"]}" stroke-width="18" stroke-linecap="round"/>'
    return out+"".join(coinflat(690+dx,850-k*46,72,t) for dx,n in ((0,3),(150,2)) for k in range(n))
def hourglass(t):
    out=poly([(300,190),(700,190),(520,500),(700,810),(300,810),(480,500)],mix(t["bg"],t["b"],.3),t["fg"],10)+poly([(368,310),(632,310),(518,495),(482,495)],t["c"])+poly([(340,790),(660,790),(500,640)],t["c"])+line((500,500),(500,650),t["c"],8)
    return out+rect(250,135,500,55,t["a"],t["fg"],5,rx=14)+rect(250,810,500,55,t["a"],t["fg"],5,rx=14)
# ---------------- accounting ----------------
def scale(t):
    out=line((500,190),(500,800),t["fg"],20)+rect(340,800,320,45,t["fg"],rx=14)+circ((500,190),30,t["c"],t["fg"],6)+line((210,275),(790,275),t["a"],18)
    for x in (210,790): out+=line((x,275),(x-115,560),t["fg"],4)+line((x,275),(x+115,560),t["fg"],4)+f'<path d="M{x-140} 560 h280 a140 75 0 0 1 -280 0z" fill="{t["b"]}" stroke="{t["fg"]}" stroke-width="5"/>'
    out+="".join(coinflat(210,520-k*42,64,t) for k in range(3))
    return out+"".join(rect(740-6*k,522-38*k,100+12*k,38,mix(t["a"],t["bg"],.2*k),t["fg"],3,rx=4) for k in range(3))
def taccount(t):
    out=rect(130,150,740,720,mix(t["bg"],t["b"],.18),t["dim"],4,rx=20)+line((190,290),(810,290),t["fg"],10)+line((500,290),(500,720),t["fg"],10); r=random.Random(6)
    L_=[210,150,95]; R_=[180,130,90,55]
    for x,v,c in ((215,L_,"a"),(525,R_,"c")):
        for k,w in enumerate(v): out+=rect(x,340+k*85,w*1.18,38,t[c],rx=10)
    assert sum(L_)==sum(R_)
    for x in (215,525): out+=line((x,745),(x+250,745),t["fg"],5)+line((x,762),(x+250,762),t["fg"],5)+rect(x,785,240,38,t["fg"],rx=10)
    return out+rect(330,200,340,46,t["fg"],rx=12)
def abacus(t):
    out=rect(130,180,740,640,"none",t["fg"],22,rx=24)+line((130,370),(870,370),t["fg"],14); digits=(1,8,4,0,2,7,5)
    for i,d in enumerate(digits):
        x=200+i*100; out+=line((x,190),(x,810),t["dim"],8); five,one=divmod(d,5); b=lambda y,on:f'<ellipse cx="{x}" cy="{y}" rx="42" ry="25" fill="{t["a"] if on else t["b"]}" stroke="{t["fg"]}" stroke-width="3"/>'
        out+=b(332 if five else 226,five)+"".join(b(408+52*k if k<one else 628+52*k-0,k<one) for k in range(4))
    return out
def ledgerchain(t):  # linked blocks
    out=""
    P=[(230,280),(500,280),(770,280),(770,560),(500,560),(230,560),(230,800),(500,800)]
    for p,q in zip(P,P[1:]): out+=line(p,q,t["c"],14)
    for i,(x,y) in enumerate(P): out+=rect(x-88,y-78,176,156,mix(t["bg"],t["b"],.45),t["a"],6,rx=20)+"".join(rect(x-60,y-48+k*32,(120,86,104)[(i+k)%3],16,t["fg"],op=.85,rx=6) for k in range(3))
    return out+rect(682,722,176,156,"none",t["dim"],5,rx=20)+line((588,800),(682,800),t["dim"],10)
def waterfall(t):
    v=[300,140,90,-110,-60,75]; y=860; x=165; out=axes(t); 
    for k in v:
        top=y-k; out+=rect(x,min(y,top),82,abs(k),t["a"] if k>0 else t["c"],rx=6)+line((x+82,top),(x+105,top),t["fg"],3); y=top; x+=105
    return out+rect(x,y,82,860-y,t["b"],rx=6)
def network(t):  # payment hub and spokes
    out=""; n=10
    for i in range(n):
        a=TAU*i/n; p=(500+350*math.cos(a),500+350*math.sin(a)); q=(500+350*math.cos(a+TAU*3/n),500+350*math.sin(a+TAU*3/n)); out+=line(p,q,t["b"],3,.6)+line(p,(500,500),t["a"],6,.8)
    for i in range(n): a=TAU*i/n; p=(500+350*math.cos(a),500+350*math.sin(a)); out+=circ(p,46,mix(t["bg"],t["b"],.5),t["a"],6)+rect(p[0]-20,p[1]-13,40,26,t["fg"],rx=5)
    return out+circ((500,500),105,t["c"],t["fg"],7)+rect(445,490,110,52,mix(t["c"],"#000000",.6))+poly([(432,488),(500,440),(568,488)],mix(t["c"],"#000000",.6))
M=[("candlestick-chart",candles,"markets","Rising candlestick chart with a five-period moving average",[G,I]),("market-downturn",downturn,"markets","Falling candlestick chart",[R,Y]),
 ("order-book-depth",depth,"markets","Cumulative buy and sell depth around a mid price",[I,S]),("ticker-board",ticker,"markets","Ticker board with invented symbols",[I,H]),
 ("bull",bull,"markets","Geometric bull head, the rising-market emblem",[L,G]),("bear",bear,"markets","Geometric bear head, the falling-market emblem",[R,Y]),
 ("supply-and-demand",supply,"economics","Supply and demand curves meeting at equilibrium",[W,D]),("lorenz-curve",lorenz,"economics","Lorenz curve below the line of equality",[W,N]),
 ("business-cycle",cycle,"economics","Expansion and contraction around a growth trend",[Y,X]),("circular-flow",flow,"economics","Households and firms joined by opposite flows",[D,T]),
 ("growth-columns",isbars,"economics","Nine-period column chart with trend line",[G,E]),("inflation-stacks",inflation,"economics","Coin stacks rising step by step, for rising prices",[W,R]),
 ("trade-globe",tradeglobe,"economics","Globe with trade routes between hubs",[D,X]),
 ("coin-stacks",stacks,"money","Four growing stacks of coins",[G,E]),("dollar-coin",coin,"money","Large milled coin with dollar sign",[S,E]),("world-currencies",currencies,"money","Dollar, euro, pound and yen roundels",[D,T]),
 ("guilloche-rosette",rosette,"money","Interlaced security-print rosette",[S,C]),("banknote",banknote,"money","Imaginary note with guilloche pattern, no country or issuer",[S,H]),("percent",percent,"money","Percent sign",[W,G]),
 ("bank-temple",temple,"banking","Classical bank front with six columns",[S,H]),("vault-door",vault,"banking","Round vault door with a five-spoke wheel",[S,N]),("piggy-bank",piggy,"banking","Piggy bank with a coin above the slot",[G,S]),
 ("payment-card",card,"banking","Payment card without brand or number",[I,S]),("payment-network",network,"banking","Institutions linked through a central hub",[T,S]),("compound-growth",compound,"banking","Compound against simple interest at nine percent over 30 periods",[G,W]),
 ("asset-allocation",donut,"investing","Ring chart of a five-part portfolio",[S,L]),("portfolio-treemap",treemap,"investing","Treemap with gains and losses",[S,I]),("efficient-frontier",frontier,"investing","Efficient frontier with the tangent line from a risk-free point",[W,E]),
 ("option-payoff",payoff,"investing","Payoff of a long call option",[I,R]),("yield-curves",yieldcurve,"investing","Normal, flat and inverted yield curves",[W,R]),
 ("value-at-risk",bell,"risk","Bell curve with the lowest five percent marked",[R,W]),("monte-carlo-paths",montecarlo,"risk","Simulated paths with their median",[R,I]),("correlation-heatmap",heat,"risk","Symmetric correlation matrix",[R,W]),
 ("insurance-umbrella",umbrella,"risk","Umbrella sheltering coins from rain",[R,S]),("time-value",hourglass,"risk","Hourglass, for time and money",[Y,W]),
 ("balance-scale",scale,"accounting","Coins weighed against bars",[N,S]),("t-account",taccount,"accounting","T-account whose two sides have equal totals",[N,C]),("abacus",abacus,"accounting","Abacus showing 1840275",[H,W]),
 ("waterfall-chart",waterfall,"accounting","Bridge from opening to closing balance",[S,W]),("linked-ledger",ledgerchain,"accounting","Chain of linked ledger blocks",[I,S])]
# ---------------- loops ----------------
def l_ticker(t):
    out='<defs><clipPath id="tc"><rect x="0" y="0" width="1000" height="1000"/></clipPath></defs>'
    for i in range(6):
        y=190+i*125; c=tapecells(i); d=-2080 if i%2==0 else 2080; x0=0 if i%2==0 else -2080
        out+=rect(0,y-52,1000,100,mix(t["bg"],t["b"],.22),t["dim"],2,rx=12)+f'<g clip-path="url(#tc)"><g>{tickerrow(y,c+c,t,x0)}<animateTransform attributeName="transform" type="translate" from="0 0" to="{d} 0" dur="{26+i*4}s" repeatCount="indefinite"/></g></g>'
    return out
def l_candles(t):
    P=candle_geom(ohlc()); n=len(P); out=grid(t)
    for i,g in enumerate(P):
        k=.04+.7*i/n; out+=f'<g opacity="1">{candle(g,t)}<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{k:.3f};{k+.03:.3f};0.94;1" dur="12s" repeatCount="indefinite"/></g>'
    return out
def l_paths(t):
    out=axes(t)
    for i,p in enumerate(mcpaths()):
        out+=path(p,(t["a"],t["b"],t["c"])[i%3],3,.65,extra='pathLength="100" stroke-dasharray="100"').replace("/>",f'><animate attributeName="stroke-dashoffset" values="100;0;0;100" keyTimes="0;0.6;0.92;1" dur="10s" begin="{-(i%5)*.12:.2f}s" repeatCount="indefinite"/></path>')
    return out
def l_flow(t):
    out=flow(t)
    for r,c,d in ((330,t["fg"],1),(255,t["fg"],-1)):
        for half in (0,1):
            a0,a1=((-math.pi+.4,-.4),(.4,math.pi-.4))[half]
            P=arc(500,500,r,a0,a1) if d>0 else arc(500,500,r,a1,a0); m="M"+" L".join(f"{f(x)} {f(y)}" for x,y in P)
            for k in range(3): out+=f'<circle r="13" fill="{c}"><animateMotion path="{m}" dur="6s" begin="{-k*2}s" repeatCount="indefinite"/></circle>'
    return out
def l_coin(t):
    return f'<g transform="translate(500 0)"><g><g transform="translate(-500 0)">{coin(t)}</g><animateTransform attributeName="transform" type="scale" values="1 1;0.04 1;1 1" keyTimes="0;0.5;1" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" dur="6s" repeatCount="indefinite"/></g></g>'
def l_vault(t):
    b=vault(t); i=b.index(f'<circle cx="500" cy="500" r="200"'); return b[:i]+f'<g>{b[i:]}<animateTransform attributeName="transform" type="rotate" values="0 500 500;216 500 500;216 500 500;0 500 500" keyTimes="0;0.4;0.6;1" dur="14s" repeatCount="indefinite"/></g>'
LOOPS=[("scrolling-ticker",l_ticker,"Ticker rows moving in opposite directions, invented symbols",[I,H]),("candles-appearing",l_candles,"Candlesticks appearing one after another",[G,I]),
 ("simulated-paths",l_paths,"Simulated price paths drawing themselves",[R,I]),("economy-flow",l_flow,"Tokens circulating between households and firms",[D,T]),
 ("turning-guilloche",turning(rosette,80),"Slowly turning security-print rosette",[S,C]),("turning-coin",l_coin,"Coin turning on its axis",[S,E]),("vault-wheel",l_vault,"Vault wheel turning and returning",[S,N])]
if __name__=="__main__":
    K=A+"/finance_kit"; shutil.rmtree(K,ignore_errors=True); index=[]; THEMES=list(TH)
    def write(sub,name,theme,content,desc,values,use,topic):
        os.makedirs(f"{K}/{sub}",exist_ok=True); fn=f"{name}--{theme}.svg"; open(f"{K}/{sub}/{fn}","w",encoding="utf-8").write(content)
        index.append(dict(kit="finance",file=f"{sub}/{fn}",name=name,type=sub,topic=topic,theme=theme,description=desc,culture_values=values,suggested_use=use,origin="original artwork generated by tools/finance_kit.py"))
    for k,(name,m,topic,desc,values) in enumerate(M):
        for th in ("ink","paper"): write("elements",name,th,svg(1000,1000,m(TH[th])),desc,values,"transparent layer for "+("dark" if th=="ink" else "light")+" backgrounds",topic)
        for sub,(w,h),step in (("desktop",(1920,1080),0),("mobile",(1080,1920),1)):
            th=THEMES[(k+step)%4]; defs,bg=backdrop(w,h,TH[th])
            write(sub,name,th,svg(w,h,bg+place(m(TH[th]),w,h),defs),desc,values,"login screen: art right, form left" if w>h else "mobile: art top, form bottom",topic)
    for k,(name,m,desc,values) in enumerate(LOOPS):
        th=("ink","lime","blueprint","paper")[k%4]; defs,bg=backdrop(1920,1080,TH[th])
        write("loops",name,th,svg(1920,1080,bg+place(m(TH[th]),1920,1080),defs),desc,values,"animated login background",name)
    json.dump(index,open(K+"/kit.json","w"),indent=1,ensure_ascii=False)
    with open(K+"/kit.csv","w",newline="",encoding="utf-8") as fh:
        w=csv.DictWriter(fh,fieldnames=list(index[0])); w.writeheader()
        for r in index: w.writerow({k:";".join(v) if isinstance(v,list) else v for k,v in r.items()})
    print(len(index),dict(collections.Counter(r["type"] for r in index)))
