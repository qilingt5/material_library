"""Drawing primitives for the original Christmas artwork (SVG strings). Deterministic."""
import math, random, itertools
TAU=math.tau
_ids=itertools.count()
def reset():
    global _ids; _ids=itertools.count()
def uid(): return f"i{next(_ids)}"
def f(v): return f"{v:.1f}".rstrip("0").rstrip(".")
def mix(a,b,t):
    a,b=[int(a[i:i+2],16) for i in (1,3,5)],[int(b[i:i+2],16) for i in (1,3,5)]
    return "#"+"".join(f"{int(x+(y-x)*max(0,min(1,t))):02x}" for x,y in zip(a,b))
def stops(S): return "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o,c,a in S)
def lin(S,x1=0,y1=0,x2=0,y2=1,units=""):
    i=uid(); return f"url(#{i})", f'<defs><linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" {units}>{stops(S)}</linearGradient></defs>'
def rad(S,cx=0.5,cy=0.5,r=0.5):
    i=uid(); return f"url(#{i})", f'<defs><radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}">{stops(S)}</radialGradient></defs>'
def circle(x,y,r,fill,op=1,extra=""): return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{fill}" fill-opacity="{op}" {extra}/>'
def path(d,fill="none",stroke="none",w=1,op=1,extra=""): return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{f(w)}" opacity="{op}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
def rect(x,y,w,h,fill,rx=0,op=1,extra=""): return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(rx)}" fill="{fill}" fill-opacity="{op}" {extra}/>'
def poly(P,fill,op=1,extra=""): return f'<polygon points="{" ".join(f"{f(x)},{f(y)}" for x,y in P)}" fill="{fill}" fill-opacity="{op}" {extra}/>'
def g(body,tr="",extra=""): return f'<g transform="{tr}" {extra}>{body}</g>'
def glow(x,y,r,col,op=0.8):
    u,d=rad([(0,col,op),(0.45,col,op*0.35),(1,col,0)]); return d+circle(x,y,r,u)
# ---------------- ornaments ----------------
BAUBLE={"ruby":("#ff8a8f","#c4122f","#4a0313"),"gold":("#fff0b8","#d8a227","#5c3a06"),"emerald":("#8ee8b4","#0f8a53","#032e1e"),
 "sapphire":("#9cc8ff","#1b54b8","#061a44"),"pearl":("#ffffff","#d9dde6","#7b8296"),"plum":("#e3a8ff","#7a2a9c","#2a0838")}
def bauble(x,y,r,colour="ruby",deco="plain",string=0,seed=0):
    hi,mid,lo=BAUBLE[colour]; rnd=random.Random(seed); out=""
    if string: out+=path(f"M{f(x)} {f(y-r*1.2-string)}V{f(y-r*1.18)}",stroke="#e8c877",w=max(1.5,r*0.016))
    u,d=rad([(0,hi,1),(0.38,mid,1),(1,lo,1)],0.36,0.32,0.72); out+=d+circle(x,y,r,u)
    c=uid(); out+=f'<defs><clipPath id="{c}"><circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}"/></clipPath></defs>'
    gold,gd=lin([(0,"#fff6d0",1),(0.5,"#e3b84a",1),(1,"#8a6113",1)],0,0,1,1); out+=gd; dc=""
    if deco=="bands":
        for k,wd in ((-0.18,0.11),(0.02,0.035),(0.14,0.035)): dc+=path(f"M{f(x-r)} {f(y+r*k)}Q{f(x)} {f(y+r*(k+0.3))} {f(x+r)} {f(y+r*k)}",stroke=gold,w=r*wd,op=0.95)
    elif deco=="filigree":
        for i in range(6):
            x0,x1=x-r+i*r/3,x-r+(i+1)*r/3
            dc+=path(f"M{f(x0)} {f(y)}Q{f((x0+x1)/2)} {f(y-r*0.42)} {f(x1)} {f(y)}Q{f((x0+x1)/2)} {f(y+r*0.42)} {f(x0)} {f(y)}Z",stroke=gold,w=r*0.022)
            dc+=circle((x0+x1)/2,y,r*0.045,gold)+circle(x1,y-r*0.33,r*0.028,gold)+circle(x1,y+r*0.33,r*0.028,gold)
        for k in (-0.44,0.44): dc+=path(f"M{f(x-r)} {f(y+r*k)}Q{f(x)} {f(y+r*(k+0.16))} {f(x+r)} {f(y+r*k)}",stroke=gold,w=r*0.035)
    elif deco=="stars":
        for _ in range(16):
            px,py=x+rnd.uniform(-0.8,0.8)*r,y+rnd.uniform(-0.6,0.75)*r; dc+=star(px,py,r*rnd.uniform(0.04,0.1),gold,5,0.45,0.95)
    elif deco=="flake": dc+=g(snowflake(0,0,r*0.62,3,"#ffffff",0.92),f"translate({f(x+r*0.05)} {f(y+r*0.1)}) scale(1 0.96)")
    elif deco=="zigzag":
        P=" L".join(f"{f(x-r+i*r/6)} {f(y+(r*0.16 if i%2 else -r*0.04))}" for i in range(13))
        dc+=path("M"+P,stroke=gold,w=r*0.06)+path("M"+P,stroke="#ffffff",w=r*0.014,extra=f'transform="translate(0 {f(r*0.13)})"')
    out+=f'<g clip-path="url(#{c})">{dc}</g>'
    u,d=rad([(0,"#000000",0),(0.72,"#000000",0),(1,"#000000",0.38)]); out+=d+circle(x,y,r,u)
    u,d=rad([(0,"#ffffff",0.95),(0.55,"#ffffff",0.28),(1,"#ffffff",0)]); out+=d+f'<ellipse cx="{f(x-r*0.38)}" cy="{f(y-r*0.42)}" rx="{f(r*0.34)}" ry="{f(r*0.24)}" transform="rotate(-38 {f(x-r*0.38)} {f(y-r*0.42)})" fill="{u}"/>'
    out+=path(f"M{f(x+r*0.82)} {f(y+r*0.18)}A{f(r*0.85)} {f(r*0.85)} 0 0 1 {f(x+r*0.12)} {f(y+r*0.86)}",stroke="#ffffff",w=r*0.035,op=0.45)
    out+=circle(x+r*0.42,y-r*0.3,r*0.035,"#ffffff",0.8)
    out+=rect(x-r*0.17,y-r*1.13,r*0.34,r*0.19,gold,r*0.04)+"".join(path(f"M{f(x-r*0.12+i*r*0.06)} {f(y-r*1.12)}v{f(r*0.16)}",stroke="#7a5210",w=r*0.012,op=0.6) for i in range(5))
    out+=f'<ellipse cx="{f(x)}" cy="{f(y-r*1.17)}" rx="{f(r*0.07)}" ry="{f(r*0.09)}" fill="none" stroke="{gold}" stroke-width="{f(r*0.03)}"/>'
    return out
def star(x,y,r,fill,n=5,inner=0.45,op=1,rot=0):
    return poly([(x+(r if i%2==0 else r*inner)*math.sin(TAU*i/(2*n)+rot),y-(r if i%2==0 else r*inner)*math.cos(TAU*i/(2*n)+rot)) for i in range(2*n)],fill,op)
def snowflake(x,y,r,seed,col="#ffffff",op=1,w=None):
    rnd=random.Random(seed); w=w or r*0.045
    twigs=[(t,rnd.uniform(0.16,0.4)*(1.15-t)) for t in sorted(rnd.sample([0.25,0.38,0.5,0.62,0.74,0.86],rnd.randint(2,4)))]
    arm=f"M0 0V{f(-r)}"
    for t,l in twigs:
        for s in (-1,1): arm+=f"M0 {f(-r*t)}l{f(s*r*l*0.87)} {f(-r*l*0.5)}"
    out="".join(g(path(arm,stroke=col,w=w),f"rotate({i*60})") for i in range(6))
    k=rnd.choice((0.18,0.26,0.34)); hexa=[(r*k*math.sin(TAU*i/6),-r*k*math.cos(TAU*i/6)) for i in range(6)]
    out+=poly(hexa,"none",extra=f'stroke="{col}" stroke-width="{f(w*0.8)}"')+"".join(circle(r*math.sin(TAU*i/6),-r*math.cos(TAU*i/6),w*0.9,col) for i in range(6))
    return g(out,f"translate({f(x)} {f(y)})",f'opacity="{op}"')
# ---------------- foliage ----------------
GREENS=["#0d3b2a","#145236","#1d6b42","#2c8250","#4f9a62"]
def needles(spines,rnd,length,width,greens=GREENS,snow=0.0,per=2.6):
    """spines: list of polylines; needles fan along them. One compact path per shade."""
    buckets=[[] for _ in greens]; white=[]
    for S in spines:
        for (x0,y0),(x1,y1) in zip(S,S[1:]):
            d=math.hypot(x1-x0,y1-y0); a=math.atan2(y1-y0,x1-x0)
            for i in range(max(1,int(d/per))):
                t=rnd.random(); px,py=x0+(x1-x0)*t,y0+(y1-y0)*t
                for s in (-1,1):
                    na=a+s*rnd.uniform(0.45,1.15); l=length*rnd.uniform(0.6,1.2); dx,dy=math.cos(na)*l,math.sin(na)*l
                    k=min(len(greens)-1,int(rnd.random()*len(greens)*0.9+(1.2 if dy<0 else 0)))
                    buckets[k].append(f"M{f(px)} {f(py)}l{f(dx)} {f(dy)}")
                    if snow and dy<-l*0.3 and rnd.random()<snow: white.append(f"M{f(px+dx*0.55)} {f(py+dy*0.55)}l{f(dx*0.45)} {f(dy*0.45)}")
    out="".join(path("".join(b),stroke=c,w=width) for b,c in zip(buckets,greens) if b)
    return out+(path("".join(white),stroke="#f4f8ff",w=width*1.7) if white else "")
def pine(cx,top,base,half,seed,snow=0.0,greens=GREENS,trunk=True):
    rnd=random.Random(seed); h=base-top; spines=[[(cx,top),(cx,base-h*0.05)]]
    tiers=int(h/24)
    for i in range(1,tiers+1):
        t=i/tiers; y=top+h*0.95*t; reach=half*(0.1+0.9*t**0.9)
        for s in (-1,1):
            r=reach*rnd.uniform(0.8,1.08); droop=r*rnd.uniform(0.18,0.34)
            spines.append([(cx,y-droop*0.9),(cx+s*r*0.4,y-droop*0.25),(cx+s*r*0.75,y+droop*0.08),(cx+s*r,y-droop*0.1)])
        spines.append([(cx,y-10),(cx+rnd.uniform(-0.3,0.3)*reach,y+rnd.uniform(6,22))])
    size=max(7,half*0.075)
    out=rect(cx-half*0.06,base-h*0.09,half*0.12,h*0.13,"#4a2c18",4) if trunk else ""
    return out+needles(spines,rnd,size,max(1.6,size*0.16),greens,snow,size*0.22)
def tree_decorated(cx,top,base,half,seed,snow=0.0,topper=True,lights=True):
    rnd=random.Random(seed+1); out=pine(cx,top,base,half,seed,snow); h=base-top
    gold,gd=lin([(0,"#fff6c8",1),(1,"#c8901c",1)]); out+=gd
    rows=[(0.3,2),(0.47,3),(0.64,4),(0.81,5)]
    for k,(t,n) in enumerate(rows):  # garlands of beads
        y=top+h*t; w=half*(0.12+0.86*t**0.9)*0.92
        for i in range(int(w/7)):
            u=i/max(1,int(w/7)-1); out+=circle(cx-w+2*w*u,y-h*0.03+h*0.085*math.sin(math.pi*u),half*0.013,gold)
    cols=["ruby","gold","ruby","pearl","sapphire","gold"]
    for t,n in rows:
        w=half*(0.12+0.86*t**0.9)*0.82; y=top+h*t
        for i in range(n):
            bx=cx-w+2*w*(i+0.5)/n+rnd.uniform(-0.04,0.04)*half; out+=bauble(bx,y+h*0.07+rnd.uniform(-12,12),half*0.063,rnd.choice(cols),rnd.choice(["plain","bands","plain"]),seed=i)
    if lights:
        for _ in range(int(h/14)):
            t=rnd.uniform(0.12,0.96); w=half*(0.1+0.85*t**0.9); px,py=cx+rnd.uniform(-w,w),top+h*t
            out+=glow(px,py,half*0.055,rnd.choice(["#ffd36b","#ffe9a8","#ffb45c"]),0.9)+circle(px,py,half*0.009,"#fffbe8")
    if topper: out+=glow(cx,top,half*0.42,"#ffe08a",0.85)+star(cx,top,half*0.14,gold,5,0.44)+star(cx,top,half*0.07,"#fffbe6",5,0.44,0.9)
    return out
def holly_leaf(x,y,l,ang,dark="#0e4a2c",light="#2e8a4e"):
    P=[(0,0),(0.18,-0.2),(0.3,-0.14),(0.48,-0.27),(0.6,-0.15),(0.8,-0.19),(1.0,0)]
    def side(s):
        d=""
        for (x0,y0),(x1,y1) in zip(P,P[1:]):
            d+=f"Q{f((x0+x1)/2*l)} {f(s*(y0+y1)/2*l*0.42)} {f(x1*l)} {f(s*y1*l)}"
        return d
    back="".join(f"Q{f((x0+x1)/2*l)} {f(-(y0+y1)/2*l*0.42)} {f(x0*l)} {f(-y0*l)}" for (x1,y1),(x0,y0) in zip(P[::-1],P[::-1][1:]))
    u,d=lin([(0,light,1),(0.5,dark,1),(1,mix(dark,"#000000",0.3),1)],0,0,0.3,1)
    body=d+path("M0 0"+side(1)+back+"Z",u,"#082f1c",l*0.01)+path(f"M{f(l*0.03)} 0Q{f(l*0.5)} {f(-l*0.035)} {f(l*0.96)} 0",stroke="#9fd39a",w=l*0.014,op=0.8)
    body+="".join(path(f"M{f(l*t)} 0l{f(l*0.11)} {f(s*l*0.13)}",stroke="#9fd39a",w=l*0.007,op=0.55) for t in (0.2,0.42,0.64) for s in (-1,1))
    return g(body,f"translate({f(x)} {f(y)}) rotate({f(ang)})")
def berry(x,y,r,col="ruby"):
    hi,mid,lo=BAUBLE[col]; u,d=rad([(0,hi,1),(0.45,mid,1),(1,lo,1)],0.35,0.32,0.75)
    return d+circle(x,y,r,u)+circle(x-r*0.33,y-r*0.36,r*0.17,"#ffffff",0.9)+circle(x+r*0.12,y+r*0.5,r*0.1,"#2a0a05",0.7)
def holly_sprig(x,y,l,ang,seed=0):
    out="".join(holly_leaf(0,0,l*s,a) for a,s in ((-42,0.95),(38,1.0),(178,0.82)))
    out+="".join(berry(bx*l,by*l,l*0.085) for bx,by in ((-0.02,-0.07),(0.1,0.02),(-0.07,0.07)))
    return g(out,f"translate({f(x)} {f(y)}) rotate({f(ang)})")
def pinecone(x,y,h,ang=0):
    out=""; w=h*0.62
    for row in range(8,-1,-1):
        t=row/8; yy=-h/2+h*t; ww=w*math.sin(math.pi*(0.18+0.74*t))
        for i in range(-2,3):
            px=i*ww*0.21+(row%2)*ww*0.1; u,d=lin([(0,"#c9955f",1),(1,"#4b2a14",1)])
            out+=d+path(f"M{f(px-ww*0.16)} {f(yy)}Q{f(px)} {f(yy+h*0.17)} {f(px+ww*0.16)} {f(yy)}Q{f(px)} {f(yy-h*0.05)} {f(px-ww*0.16)} {f(yy)}Z",u,"#2e180b",h*0.008)
    return g(out,f"translate({f(x)} {f(y)}) rotate({f(ang)})")
def bow(x,y,s,col="#c4122f"):
    hi=mix(col,"#ffffff",0.3); lo=mix(col,"#000000",0.45)
    u,d=lin([(0,hi,1),(0.5,col,1),(1,lo,1)],0,0,0.4,1); out=d
    for k in (-1,1):
        out+=path(f"M{f(k*s*0.05)} {f(s*0.05)}C{f(k*s*0.2)} {f(s*0.45)} {f(k*s*0.22)} {f(s*0.65)} {f(k*s*0.55)} {f(s*1.0)}L{f(k*s*0.34)} {f(s*0.92)}L{f(k*s*0.22)} {f(s*1.08)}C{f(k*s*0.12)} {f(s*0.7)} {f(-k*s*0.02)} {f(s*0.4)} {f(-k*s*0.06)} {f(s*0.08)}Z",u)
    for k in (-1,1):
        out+=path(f"M0 0C{f(k*s*0.25)} {f(-s*0.45)} {f(k*s*0.85)} {f(-s*0.42)} {f(k*s*0.8)} {f(-s*0.02)}C{f(k*s*0.76)} {f(s*0.34)} {f(k*s*0.3)} {f(s*0.2)} 0 0Z",u)
        out+=path(f"M{f(k*s*0.08)} {f(-s*0.04)}C{f(k*s*0.28)} {f(-s*0.26)} {f(k*s*0.6)} {f(-s*0.24)} {f(k*s*0.62)} {f(-s*0.04)}C{f(k*s*0.5)} {f(s*0.04)} {f(k*s*0.28)} {f(-s*0.02)} {f(k*s*0.08)} {f(-s*0.04)}Z",lo,op=0.75)
    out+=f'<ellipse rx="{f(s*0.14)}" ry="{f(s*0.17)}" fill="{u}" stroke="{lo}" stroke-width="{f(s*0.015)}"/>'
    return g(out,f"translate({f(x)} {f(y)})")
def wreath(cx,cy,R,seed,style="classic",snow=0.0):
    rnd=random.Random(seed); spines=[]
    for i in range(150):
        a=TAU*i/150+rnd.uniform(-0.03,0.03); r=R+rnd.uniform(-0.13,0.13)*R
        a2=a+rnd.uniform(0.14,0.28); r2=r+rnd.uniform(-0.15,0.17)*R
        spines.append([(cx+r*math.cos(a),cy+r*math.sin(a)),(cx+r2*math.cos(a2),cy+r2*math.sin(a2))])
    greens={"classic":GREENS,"frost":["#2d5a58","#3f7672","#5d938c","#86b3a8","#b8d6cc"],"golden":["#31431c","#4a5c22","#6d7a2c","#98963c","#c9b45a"]}[style]
    out=needles(spines,rnd,R*0.11,max(1.8,R*0.011),greens,snow,R*0.012)
    spots=[TAU*(i+0.5)/11 for i in range(11)]
    for i,a in enumerate(spots):
        if abs(a-math.pi/2)<0.5: continue
        x,y=cx+R*math.cos(a),cy+R*math.sin(a); k=i%4
        if k==0: out+=holly_sprig(x,y,R*0.22,math.degrees(a)+90)
        elif k==1: out+=pinecone(x,y,R*0.26,math.degrees(a))
        elif k==2: out+=bauble(x,y,R*0.085,{"classic":"ruby","frost":"pearl","golden":"gold"}[style],"bands" if i%2 else "plain",seed=i)
        else: out+="".join(berry(x+rnd.uniform(-1,1)*R*0.07,y+rnd.uniform(-1,1)*R*0.07,R*0.035,{"classic":"ruby","frost":"sapphire","golden":"gold"}[style]) for _ in range(6))
    return out+bow(cx,cy+R*0.98,R*0.42,{"classic":"#c4122f","frost":"#3a6fc4","golden":"#c9971f"}[style])
def poinsettia(cx,cy,R,seed,col="#cc1832"):
    rnd=random.Random(seed); out=""
    def bract(a,l,w,base,edge):
        u,d=lin([(0,mix(base,"#000000",0.35),1),(0.5,base,1),(1,edge,1)],0,0,1,0)
        return g(d+path(f"M0 0C{f(l*0.25)} {f(-w)} {f(l*0.65)} {f(-w*0.8)} {f(l)} 0C{f(l*0.65)} {f(w*0.8)} {f(l*0.25)} {f(w)} 0 0Z",u)+path(f"M0 0Q{f(l*0.5)} {f(w*0.08)} {f(l*0.93)} 0",stroke=mix(base,"#000000",0.4),w=l*0.012,op=0.8)
            +"".join(path(f"M{f(l*t)} 0q{f(l*0.1)} {f(s*w*0.25)} {f(l*0.18)} {f(s*w*0.5)}",stroke=mix(base,"#000000",0.3),w=l*0.006,op=0.6) for t in (0.25,0.45,0.62) for s in (-1,1)),f"translate({f(cx)} {f(cy)}) rotate({f(a)})")
    for i in range(6): out+=bract(i*60+30+rnd.uniform(-8,8),R*1.12,R*0.3,"#145236","#2e8a4e")
    for i in range(8): out+=bract(i*45+rnd.uniform(-7,7),R*rnd.uniform(0.88,1.0),R*0.26,col,mix(col,"#ffffff",0.22))
    for i in range(6): out+=bract(i*60+22+rnd.uniform(-8,8),R*0.55,R*0.17,mix(col,"#000000",0.06),mix(col,"#ffffff",0.3))
    for i in range(12):
        a=rnd.uniform(0,TAU); r=rnd.uniform(0,R*0.11); out+=circle(cx+r*math.cos(a),cy+r*math.sin(a),R*0.035,"#d9b32c")+circle(cx+r*math.cos(a)-R*0.008,cy+r*math.sin(a)-R*0.008,R*0.014,"#fff2a8")
    return out
def mistletoe(cx,top,s,seed):
    rnd=random.Random(seed); out=""; nodes=[]
    def branch(x,y,a,l,depth):
        nonlocal out
        x2,y2=x+math.cos(a)*l,y+math.sin(a)*l; out+=path(f"M{f(x)} {f(y)}L{f(x2)} {f(y2)}",stroke="#6d7f2a",w=depth*s*0.008+2)
        nodes.append((x2,y2,a,depth))
        if depth>1:
            for da in (-0.55,0.55): branch(x2,y2,a+da+rnd.uniform(-0.2,0.2),l*0.8,depth-1)
    branch(cx,top+s*0.18,math.pi/2,s*0.2,4)
    for x,y,a,d in nodes:
        for da in (-0.5,0.5):
            aa=math.degrees(a+da); u,gd=lin([(0,"#8fae45",1),(1,"#4d6b22",1)],0,0,1,0)
            out+=g(gd+path(f"M0 0C{f(s*0.03)} {f(-s*0.04)} {f(s*0.11)} {f(-s*0.035)} {f(s*0.13)} 0C{f(s*0.11)} {f(s*0.035)} {f(s*0.03)} {f(s*0.04)} 0 0Z",u),f"translate({f(x)} {f(y)}) rotate({f(aa)})")
        if d<4: out+="".join(berry(x+rnd.uniform(-1,1)*s*0.025,y+rnd.uniform(-1,1)*s*0.025,s*0.018,"pearl") for _ in range(rnd.randint(1,3)))
    return out+bow(cx,top+s*0.17,s*0.2)+path(f"M{f(cx)} {f(top)}V{f(top+s*0.17)}",stroke="#c4122f",w=s*0.012)
# ---------------- objects ----------------
def gift(x,y,w,h,paper="#b3122c",ribbon="#e8c35a",pattern="dots",seed=0):
    rnd=random.Random(seed); out=f'<ellipse cx="{f(x+w/2)}" cy="{f(y+h)}" rx="{f(w*0.62)}" ry="{f(h*0.05)}" fill="#000000" opacity="0.25"/>'
    u,d=lin([(0,mix(paper,"#ffffff",0.12),1),(1,mix(paper,"#000000",0.3),1)],0,0,1,1); out+=d+rect(x,y,w,h,u,w*0.02)
    c=uid(); out+=f'<defs><clipPath id="{c}"><rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}"/></clipPath></defs>'; dc=""; ink=mix(paper,"#ffffff",0.45)
    if pattern=="dots": dc="".join(circle(x+i*w/6+(j%2)*w/12,y+j*h/7,w*0.018,ink,0.75) for i in range(7) for j in range(8))
    elif pattern=="stripes": dc="".join(path(f"M{f(x-h+i*w*0.14)} {f(y+h)}l{f(h)} {f(-h)}",stroke=ink,w=w*0.035,op=0.5) for i in range(16))
    else: dc="".join(g(snowflake(0,0,w*0.07,i*7+j,ink,0.8),f"translate({f(x+i*w/4+(j%2)*w/8)} {f(y+j*h/4)})") for i in range(5) for j in range(5))
    out+=f'<g clip-path="url(#{c})">{dc}</g>'
    r,rd=lin([(0,mix(ribbon,"#000000",0.25),1),(0.5,mix(ribbon,"#ffffff",0.35),1),(1,mix(ribbon,"#000000",0.25),1)],0,0,1,0); out+=rd
    lid=h*0.2; out+=rect(x-w*0.04,y-lid*0.35,w*1.08,lid,u,w*0.02)+rect(x-w*0.04,y+lid*0.65,w*1.08,lid*0.12,"#000000",0,0.22)
    out+=rect(x+w*0.43,y-lid*0.35,w*0.14,h+lid*0.35,r)+bow(x+w/2,y-lid*0.45,w*0.34,ribbon)
    return out
def candle(cx,base,h,w,wax="#f3ead6",flame_ref=""):
    u,d=lin([(0,mix(wax,"#000000",0.35),1),(0.35,mix(wax,"#ffffff",0.2),1),(1,mix(wax,"#000000",0.25),1)],0,0,1,0); top=base-h
    out=glow(cx,top-w*0.9,w*4.2,"#ffb74d",0.55)+d+rect(cx-w/2,top,w,h,u,w*0.08)
    out+=f'<ellipse cx="{f(cx)}" cy="{f(top)}" rx="{f(w/2)}" ry="{f(w*0.13)}" fill="{mix(wax,"#ffc46b",0.45)}"/>'
    out+=path(f"M{f(cx-w*0.42)} {f(top+w*0.04)}q{f(w*0.04)} {f(w*0.6)} {f(w*0.12)} {f(w*0.55)}q{f(w*0.09)} {f(-w*0.08)} {f(w*0.05)} {f(-w*0.45)}Z",mix(wax,"#ffffff",0.2))
    out+=path(f"M{f(cx)} {f(top)}q{f(w*0.04)} {f(-w*0.15)} 0 {f(-w*0.3)}",stroke="#2b1a10",w=w*0.05)
    fy=top-w*0.3; fl=f"M{f(cx)} {f(fy+w*0.12)}C{f(cx-w*0.42)} {f(fy-w*0.1)} {f(cx-w*0.2)} {f(fy-w*0.6)} {f(cx)} {f(fy-w*1.25)}C{f(cx+w*0.2)} {f(fy-w*0.6)} {f(cx+w*0.42)} {f(fy-w*0.1)} {f(cx)} {f(fy+w*0.12)}Z"
    u2,d2=rad([(0,"#fffef2",1),(0.5,"#ffd24a",1),(1,"#ff6a1a",0.85)],0.5,0.68,0.6)
    return out+d2+f'<g>{path(fl,u2)}{flame_ref}</g>'
def candy_cane(x,y,s,ang=0):
    d=f"M0 {f(s*0.5)}V{f(-s*0.22)}A{f(s*0.16)} {f(s*0.16)} 0 0 1 {f(s*0.32)} {f(-s*0.22)}v{f(s*0.06)}"
    out=path(d,stroke="#8d0f22",w=s*0.125)+path(d,stroke="#fbf6ee",w=s*0.11)+path(d,stroke="#cf1b34",w=s*0.11,extra=f'stroke-dasharray="{f(s*0.07)} {f(s*0.075)}" style="stroke-linecap:butt"')
    out+=path(d,stroke="#ffffff",w=s*0.02,op=0.75,extra=f'transform="translate({f(-s*0.025)} 0)"')
    return g(out,f"translate({f(x)} {f(y)}) rotate({f(ang)})")
def bell(x,y,s,ang=0):
    u,d=lin([(0,"#7a5210",1),(0.3,"#ffe9a0",1),(0.55,"#d8a227",1),(0.8,"#f6d775",1),(1,"#7a5210",1)],0,0,1,0)
    body=f"M{f(-s*0.09)} {f(-s*0.36)}C{f(-s*0.28)} {f(-s*0.3)} {f(-s*0.2)} {f(s*0.12)} {f(-s*0.4)} {f(s*0.26)}Q0 {f(s*0.38)} {f(s*0.4)} {f(s*0.26)}C{f(s*0.2)} {f(s*0.12)} {f(s*0.28)} {f(-s*0.3)} {f(s*0.09)} {f(-s*0.36)}Q0 {f(-s*0.42)} {f(-s*0.09)} {f(-s*0.36)}Z"
    out=d+circle(0,s*0.36,s*0.075,u)+path(body,u,"#6b470c",s*0.008)+path(f"M{f(-s*0.33)} {f(s*0.2)}Q0 {f(s*0.31)} {f(s*0.33)} {f(s*0.2)}",stroke="#7a5210",w=s*0.018)+path(f"M{f(-s*0.19)} {f(-s*0.12)}Q0 {f(-s*0.07)} {f(s*0.19)} {f(-s*0.12)}",stroke="#7a5210",w=s*0.014)
    out+=path(f"M{f(-s*0.12)} {f(-s*0.28)}C{f(-s*0.17)} {f(-s*0.12)} {f(-s*0.16)} {f(s*0.05)} {f(-s*0.24)} {f(s*0.16)}",stroke="#fffbe8",w=s*0.028,op=0.8)
    out+=f'<circle cy="{f(-s*0.43)}" r="{f(s*0.055)}" fill="none" stroke="{u}" stroke-width="{f(s*0.028)}"/>'
    return g(out,f"translate({f(x)} {f(y)}) rotate({f(ang)})")
def stocking(x,y,s,col="#b3122c",motif="flake",ang=0):
    u,d=lin([(0,mix(col,"#ffffff",0.14),1),(1,mix(col,"#000000",0.34),1)],0,0,1,1)
    d_="M-95 -190H95L90 40C88 90 110 110 160 118C235 130 240 235 160 248C60 262 -50 230 -85 160C-105 120 -100 40 -97 -20Z"
    out=d+path(d_,u)+path("M160 118C235 130 240 235 160 248C150 200 140 150 160 118Z",mix(col,"#000000",0.5),op=0.75)+path("M-85 160C-60 150 -20 165 -10 210C-45 205 -70 190 -85 160Z",mix(col,"#000000",0.5),op=0.75)
    out+=path(d_,stroke="#ffffff",w=3,op=0.5,extra='stroke-dasharray="10 12" transform="scale(0.93)"')
    if motif=="flake": out+=snowflake(0,-20,62,4,"#fdf8ef",0.95)+snowflake(30,110,32,9,"#fdf8ef",0.8)
    elif motif=="trees": out+="".join(poly([(tx,ty-50),(tx+32,ty+12),(tx-32,ty+12)],"#fdf8ef")+rect(tx-6,ty+12,12,14,"#fdf8ef") for tx,ty in ((-48,-30),(32,-30),(-8,60)))
    else: out+="".join(path(f"M-96 {yy}H92",stroke="#fdf8ef",w=16) for yy in (-90,-50))+"".join(star(sx,30,22,"#f0cf6a") for sx in (-50,5,58))
    out+=rect(-112,-250,224,80,"#fbf6ea",30)+"".join(path(f"M{xx} -240q8 30 0 60",stroke="#d9d0bd",w=5,op=0.8) for xx in range(-90,100,22))
    out+=f'<circle cx="75" cy="-262" r="22" fill="none" stroke="#e8c35a" stroke-width="8"/>'
    return g(out,f"translate({f(x)} {f(y)}) rotate({f(ang)}) scale({f(s/500)})")
def snowman(cx,base,s,seed=0):
    u,d=rad([(0,"#ffffff",1),(0.6,"#e6eefa",1),(1,"#a9bddb",1)],0.38,0.32,0.75); out=d
    out+=f'<ellipse cx="{f(cx)}" cy="{f(base)}" rx="{f(s*0.38)}" ry="{f(s*0.04)}" fill="#27406b" opacity="0.3"/>'
    b=base-s*0.25; m=b-s*0.34; h=m-s*0.26
    for x,y,r in ((cx,b,s*0.27),(cx,m,s*0.19),(cx,h,s*0.135)): out+=circle(x,y,r,u)
    for k in (-1,1): out+=path(f"M{f(cx+k*s*0.16)} {f(m)}l{f(k*s*0.2)} {f(-s*0.1)}l{f(k*s*0.07)} {f(-s*0.09)}M{f(cx+k*s*0.36)} {f(m-s*0.1)}l{f(k*s*0.11)} {f(-s*0.01)}",stroke="#5a3b22",w=s*0.02)
    out+=path(f"M{f(cx-s*0.14)} {f(h+s*0.1)}Q{f(cx)} {f(h+s*0.17)} {f(cx+s*0.14)} {f(h+s*0.1)}",stroke="#c4122f",w=s*0.065)+path(f"M{f(cx+s*0.07)} {f(h+s*0.14)}q{f(s*0.05)} {f(s*0.12)} {f(s*0.03)} {f(s*0.22)}",stroke="#c4122f",w=s*0.06)
    out+=rect(cx-s*0.1,h-s*0.27,s*0.2,s*0.16,"#1d1f2b",s*0.012)+rect(cx-s*0.155,h-s*0.125,s*0.31,s*0.035,"#1d1f2b",s*0.015)+rect(cx-s*0.1,h-s*0.16,s*0.2,s*0.035,"#c4122f")
    out+="".join(circle(cx+k*s*0.045,h-s*0.025,s*0.016,"#1d1f2b") for k in (-1,1))+path(f"M{f(cx)} {f(h+s*0.005)}l{f(s*0.14)} {f(s*0.03)}l{f(-s*0.14)} {f(s*0.012)}Z","#f08a1c")
    out+="".join(circle(cx+math.sin(i/6*1.6-0.8)*s*0.06,h+s*0.055+math.cos(i/6*1.6-0.8)*s*0.015,s*0.008,"#1d1f2b") for i in range(7))
    return out+"".join(circle(cx,m-s*0.07+i*s*0.075,s*0.018,"#1d1f2b") for i in range(3))
def gingerbread(cx,cy,s):
    u,d=rad([(0,"#d99752",1),(1,"#9a5a24",1)],0.45,0.35,0.7)
    body="M0 -95V-10M0 -20L-95 -40M0 -20L95 -40M0 0V45M0 45L-58 140M0 45L58 140"
    out=d+path(body,stroke="#6f3d15",w=82)+circle(0,-135,70,"#6f3d15")+path(body,stroke="#b8763a",w=74)+circle(0,-135,66,u)
    ic="#fff8ee"
    out+="".join(circle(k*24,-150,9,"#3a1e0c") for k in (-1,1))+path("M-28 -118Q0 -92 28 -118",stroke=ic,w=9)+"".join(circle(0,yy,13,c) for yy,c in ((-35,"#c4122f"),(0,"#1d6b42"),(35,"#c4122f")))
    for x,y,a in ((-88,-40,-12),(88,-40,12),(-52,128,34),(52,128,-34)): out+=path("M-24 0q8 -12 16 0t16 0t16 0",stroke=ic,w=8,extra=f'transform="translate({x} {y}) rotate({a+90 if abs(x)>60 else a})"')
    return g(out,f"translate({f(cx)} {f(cy)}) scale({f(s/450)})")
def house(x,base,w,h,wall="#7a3b2e",roof="#2b2f4a",seed=0,lit="#ffd27a"):
    rnd=random.Random(seed); u,d=lin([(0,wall,1),(1,mix(wall,"#000000",0.35),1)]); top=base-h; rh=w*0.45
    out=d+rect(x+w*0.68,top-rh*0.75,w*0.12,rh*0.6,"#3a2a30")+rect(x+w*0.66,top-rh*0.8,w*0.16,w*0.05,"#eef4ff",3)
    out+=rect(x,top,w,h,u)+poly([(x-w*0.1,top+2),(x+w/2,top-rh),(x+w*1.1,top+2)],roof)
    out+=path(f"M{f(x-w*0.1)} {f(top)}L{f(x+w/2)} {f(top-rh)}L{f(x+w*1.1)} {f(top)}",stroke="#f4f8ff",w=w*0.075)
    cols=2 if w<150 else 3
    for i in range(cols):
        wx=x+w*(i+0.5)/cols-w*0.09; wy=top+h*0.18; on=rnd.random()>0.12
        if on: out+=glow(wx+w*0.09,wy+w*0.11,w*0.34,lit,0.55)
        out+=rect(wx,wy,w*0.18,w*0.21,lit if on else "#20263f",3)+path(f"M{f(wx+w*0.09)} {f(wy)}v{f(w*0.21)}M{f(wx)} {f(wy+w*0.105)}h{f(w*0.18)}",stroke="#5a3320",w=max(1.5,w*0.014))
    dx=x+w*0.5-w*0.11; out+=rect(dx,base-h*0.4,w*0.22,h*0.4,"#3c2016",w*0.1)+circle(dx+w*0.17,base-h*0.2,w*0.015,"#e8c35a")
    return out+g(needles([[(dx+w*0.11+w*0.085*math.cos(a),base-h*0.3+w*0.085*math.sin(a)) for a in [TAU*i/20 for i in range(21)]]],rnd,w*0.035,max(1,w*0.01),GREENS,0,w*0.012))+circle(dx+w*0.11,base-h*0.3+w*0.085,w*0.022,"#c4122f")
def reindeer_head(cx,cy,s,col="#f0d9a0"):
    antler="M-45 -70C-90 -130 -150 -135 -175 -220C-180 -245 -172 -270 -160 -290M-100 -125C-110 -170 -95 -200 -105 -240M-150 -170C-190 -180 -215 -200 -230 -235M-105 -200C-130 -225 -135 -240 -135 -262"
    ear="M-55 -55C-110 -75 -150 -55 -165 -25C-130 0 -85 -5 -55 -25Z"
    out=""
    for k in (1,-1): out+=g(path(antler,stroke=col,w=17)+path(ear,col)+path("M-70 -48C-105 -58 -130 -45 -142 -28C-115 -18 -90 -20 -70 -32Z","#7a4a30",op=0.75),f"scale({k} 1)")
    out+=path("M0 -95C55 -95 80 -55 72 0C62 60 48 120 38 160C25 195 -25 195 -38 160C-48 120 -62 60 -72 0C-80 -55 -55 -95 0 -95Z",col)
    out+="".join(path(f"M{k*48} -12q{k*-14} -10 {k*-28} 4",stroke="#3a2416",w=11) for k in (-1,1))
    out+=path("M-30 146C-30 122 30 122 30 146C30 168 8 176 0 176C-8 176 -30 168 -30 146Z","#3a2416")
    out+="".join(path(f"M{k*6} 140q{k*8} -6 {k*14} 0",stroke="#ffffff",w=4,op=0.5) for k in (1,))
    return g(out,f"translate({f(cx)} {f(cy)}) scale({f(s/520)})")
def lantern(cx,top,s):
    gold,d=lin([(0,"#8a6113",1),(0.5,"#f6d775",1),(1,"#8a6113",1)],0,0,1,0)
    out=d+glow(cx,top+s*0.55,s*0.75,"#ffb74d",0.6)
    u,d2=lin([(0,"#ffe7a8",0.85),(1,"#ff9d3a",0.6)]); out+=d2
    out+=f'<circle cx="{f(cx)}" cy="{f(top+s*0.09)}" r="{f(s*0.07)}" fill="none" stroke="{gold}" stroke-width="{f(s*0.022)}"/>'
    out+=poly([(cx-s*0.26,top+s*0.3),(cx-s*0.12,top+s*0.16),(cx+s*0.12,top+s*0.16),(cx+s*0.26,top+s*0.3)],gold)+rect(cx-s*0.22,top+s*0.3,s*0.44,s*0.52,u)
    out+=candle(cx,top+s*0.81,s*0.2,s*0.1)
    out+="".join(rect(cx+x*s-s*0.013,top+s*0.3,s*0.026,s*0.52,gold) for x in (-0.22,-0.09,0.09,0.22))
    return out+rect(cx-s*0.26,top+s*0.28,s*0.52,s*0.04,gold,4)+rect(cx-s*0.27,top+s*0.81,s*0.54,s*0.07,gold,8)
# ---------------- scenery ----------------
def sky(w,h,cols):
    u,d=lin([(i/(len(cols)-1),c,1) for i,c in enumerate(cols)]); return d+rect(0,0,w,h,u)
def stars_field(w,h,n,seed,col="#fff6da"):
    rnd=random.Random(seed); out=""
    for i in range(n):
        x,y=rnd.uniform(0,w),rnd.uniform(0,h)**1.0; r=rnd.choice((0.9,1.2,1.6,2.2))
        out+=circle(x,y,r,col,round(rnd.uniform(0.35,0.95),2))
        if i%23==0: out+=glow(x,y,14,col,0.5)+star(x,y,8,col,4,0.14,0.9)
    return out
def snowfall(w,h,n,seed,rmax=5.0):
    rnd=random.Random(seed); out=""
    for _ in range(n):
        r=1+rnd.random()**3*rmax; out+=circle(rnd.uniform(0,w),rnd.uniform(0,h),r,"#ffffff",round(rnd.uniform(0.3,0.9)*(0.6 if r>4 else 1),2))
    return out
def hill(w,h,y,amp,seed,top,bottom):
    rnd=random.Random(seed); P=[(x,y+amp*math.sin(x/w*TAU*rnd.uniform(0.6,1.4)+seed)+rnd.uniform(-amp,amp)*0.25) for x in [w*i/6 for i in range(7)]]
    d=f"M{f(-20)} {f(h+20)}L-20 {f(P[0][1])}"
    for (x0,y0),(x1,y1) in zip(P,P[1:]): d+=f"C{f(x0+(x1-x0)/2)} {f(y0)} {f(x0+(x1-x0)/2)} {f(y1)} {f(x1)} {f(y1)}"
    u,gd=lin([(0,top,1),(1,bottom,1)]); return gd+path(d+f"L{f(w+20)} {f(h+20)}Z",u),P
def hill_y(P,x):
    for (x0,y0),(x1,y1) in zip(P,P[1:]):
        if x0<=x<=x1:
            t=(x-x0)/(x1-x0); return y0+(y1-y0)*t*t*(3-2*t)
    return P[-1][1]
def fir_flat(x,base,h,col,snow=""):
    out=""; w=h*0.46
    for i,(ty,hh,ww) in enumerate(((0.0,0.42,0.55),(0.2,0.46,0.78),(0.42,0.5,1.0))):
        t=base-h+h*ty; b=t+h*hh
        out+=path(f"M{f(x)} {f(t)}Q{f(x+w*ww*0.2)} {f(t+h*hh*0.6)} {f(x+w*ww/1.0*0.95)} {f(b)}Q{f(x)} {f(b-h*0.07)} {f(x-w*ww*0.95)} {f(b)}Q{f(x-w*ww*0.2)} {f(t+h*hh*0.6)} {f(x)} {f(t)}Z",col)
        if snow: out+=path(f"M{f(x)} {f(t)}Q{f(x+w*ww*0.12)} {f(t+h*hh*0.3)} {f(x+w*ww*0.35)} {f(t+h*hh*0.55)}Q{f(x)} {f(t+h*hh*0.36)} {f(x-w*ww*0.35)} {f(t+h*hh*0.55)}Q{f(x-w*ww*0.12)} {f(t+h*hh*0.3)} {f(x)} {f(t)}Z",snow,op=0.9)
    return out+rect(x-h*0.025,base-h*0.09,h*0.05,h*0.1,col)
def forest(P,w,n,seed,hmin,hmax,col,snow="",sink=6,keep=None):
    rnd=random.Random(seed); out=""
    for x in sorted((rnd.uniform(-30,w+30) for _ in range(n)),key=lambda x:hill_y(P,x)):
        if keep and not keep(x): continue
        out+=fir_flat(x,hill_y(P,x)+sink,rnd.uniform(hmin,hmax),col,snow)
    return out
