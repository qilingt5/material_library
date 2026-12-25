"""Original SVG artwork for AI and geometry: elements, login backgrounds and animated loops.
Deterministic. Writes assets/ai_kit/, assets/geometry_kit/ and AI_GEOMETRY_KIT.md."""
import math, random, json, os, csv, itertools, shutil, collections
ROOT="/home/user/material_library"; A=ROOT+"/assets"
PHI=(1+5**0.5)/2; TAU=math.tau
TH={"ink":dict(bg="#0b1030",bg2="#1d1650",fg="#e6ecff",a="#35d6ff",b="#8b6cff",c="#ff6fae",dim="#46508c"),
    "paper":dict(bg="#f4eee1",bg2="#e9e0cd",fg="#1a2142",a="#e4572e",b="#1f7a8c",c="#d99a2b",dim="#b9ae97"),
    "lime":dict(bg="#101014",bg2="#1b1b24",fg="#f4f4f0",a="#c8f31d",b="#7b3cf0",c="#17c8c8",dim="#4a4a58"),
    "blueprint":dict(bg="#0a2c6e",bg2="#103c8c",fg="#e4f2ff",a="#82cdff",b="#4aa3ff",c="#ffd35a",dim="#3a6cc0")}
def f(x): return f"{x:.1f}".rstrip("0").rstrip(".")
def pts(P): return " ".join(f"{f(x)},{f(y)}" for x,y in P)
def line(p,q,col,w=2,op=1,extra=""): return f'<line x1="{f(p[0])}" y1="{f(p[1])}" x2="{f(q[0])}" y2="{f(q[1])}" stroke="{col}" stroke-width="{w}" stroke-opacity="{op}" stroke-linecap="round" {extra}/>'
def circ(p,r,fill="none",stroke="none",w=2,op=1,inner=""): return f'<circle cx="{f(p[0])}" cy="{f(p[1])}" r="{f(r)}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" opacity="{op}">{inner}</circle>'
def poly(P,fill="none",stroke="none",w=2,op=1): return f'<polygon points="{pts(P)}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round"/>'
def path(P,col,w=3,op=1,close=False,fill="none",extra=""):
    return f'<path d="M{" L".join(f"{f(x)} {f(y)}" for x,y in P)}{"Z" if close else ""}" fill="{fill}" stroke="{col}" stroke-width="{w}" stroke-opacity="{op}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'
def rect(x,y,w,h,fill="none",stroke="none",sw=2,op=1,rx=0): return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{rx}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"/>'
def mix(a,b,t):
    a,b=[int(a[i:i+2],16) for i in (1,3,5)],[int(b[i:i+2],16) for i in (1,3,5)]
    return "#"+"".join(f"{int(x+(y-x)*t):02x}" for x,y in zip(a,b))
# ================= solids =================
def perms(v,cyclic=True):
    out=set()
    orders=[(0,1,2),(1,2,0),(2,0,1)] if cyclic else list(itertools.permutations(range(3)))
    for s in itertools.product((1,-1),repeat=3):
        q=[v[i]*s[i] for i in range(3)]
        for o in orders: out.add(tuple(round(q[i],9)+0.0 for i in o))
    return sorted(out)
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def unit(a):
    n=math.sqrt(dot(a,a)) or 1; return tuple(x/n for x in a)
def hull(V):
    faces={}
    for i,j,k in itertools.combinations(range(len(V)),3):
        n=unit(cross(sub(V[j],V[i]),sub(V[k],V[i]))); d=dot(n,V[i])
        if abs(d)<1e-6: continue
        if d<0: n,d=tuple(-x for x in n),-d
        key=tuple(round(x,4) for x in n)
        if key in faces or any(dot(n,p)>d+1e-6 for p in V): continue
        on=[m for m,p in enumerate(V) if abs(dot(n,p)-d)<1e-6]
        c=tuple(sum(V[m][t] for m in on)/len(on) for t in range(3)); u=unit(sub(V[on[0]],c)); v=cross(n,u)
        faces[key]=sorted(on,key=lambda m:math.atan2(dot(sub(V[m],c),v),dot(sub(V[m],c),u)))
    F=list(faces.values()); E={tuple(sorted((F_[i],F_[(i+1)%len(F_)]))) for F_ in F for i in range(len(F_))}
    assert len(V)-len(E)+len(F)==2, "not a closed polyhedron"
    return F,sorted(E)
SOLIDS={"tetrahedron":[(1,1,1),(1,-1,-1),(-1,1,-1),(-1,-1,1)],"cube":perms((1,1,1)),"octahedron":perms((1,0,0),False),
 "dodecahedron":sorted(set(perms((1,1,1))+perms((0,1/PHI,PHI)))),"icosahedron":perms((0,1,PHI)),
 "cuboctahedron":perms((1,1,0),False),"icosidodecahedron":sorted(set(perms((0,0,PHI))+perms((.5,PHI/2,PHI**2/2)))),
 "truncated-icosahedron":sorted(set(perms((0,1,3*PHI))+perms((1,2+PHI,2*PHI))+perms((PHI,2,2*PHI+1))))}
HULLS={k:hull(v) for k,v in SOLIDS.items()}
def rot(p,ax,ay):
    x,y,z=p; x,z=x*math.cos(ay)+z*math.sin(ay),-x*math.sin(ay)+z*math.cos(ay)
    y,z=y*math.cos(ax)-z*math.sin(ax),y*math.sin(ax)+z*math.cos(ax); return (x,y,z)
def fitv(V,r=400):
    k=r/max(math.sqrt(dot(p,p)) for p in V); return [tuple(c*k for c in p) for p in V]
def proj(p,c=500): return (c+p[0],c-p[1])
def shade(t,faces,V):  # faces = list of vertex-coordinate lists, drawn back to front
    out=[]; L=unit((-0.5,0.7,0.6))
    for F in sorted(faces,key=lambda F:sum(p[2] for p in F)/len(F)):
        cen=tuple(sum(p[i] for p in F)/len(F) for i in range(3)); n=unit(cross(sub(F[1],F[0]),sub(F[2],F[0])))
        if dot(n,cen)<0: n=tuple(-x for x in n)
        if n[2]<0: continue
        lum=max(0,dot(n,L)); col=mix(mix(t["b"],"#000000",0.45),t["a"],lum)
        out.append(poly([proj(p) for p in F],col,t["fg"],2.5))
    return "".join(out)
def solid(name):
    def m(t):
        V=[rot(p,*((0.4,-0.6) if name=="tetrahedron" else (0.45,0.6))) for p in fitv(SOLIDS[name])]; return shade(t,[[V[i] for i in F] for F in HULLS[name][0]],V)
    return m
def wire(name,t,V,E):
    out=[]
    for i,j in sorted(E,key=lambda e:V[e[0]][2]+V[e[1]][2]):
        z=(V[i][2]+V[j][2])/800; out.append(line(proj(V[i]),proj(V[j]),t["a"] if z>0 else t["fg"],3+2*max(0,z),0.9 if z>0 else 0.35))
    return "".join(out)+"".join(circ(proj(p),7 if p[2]>0 else 5,t["c"],op=1 if p[2]>0 else 0.45) for p in V)
def wiresolid(name): return lambda t: wire(name,t,[rot(p,0.45,0.6) for p in fitv(SOLIDS[name])],HULLS[name][1])
def stella(t):
    k=270; F=[]
    for sx,sy,sz in itertools.product((1,-1),repeat=3):
        tip=(sx*k,sy*k,sz*k); base=[(sx*k,0,0),(0,sy*k,0),(0,0,sz*k)]
        F+=[[tip,base[i],base[(i+1)%3]] for i in range(3)]
    R=[[rot(p,0.45,0.55) for p in q] for q in F]; out=[]; L=unit((-0.5,0.7,0.6))
    for q in sorted(R,key=lambda q:sum(p[2] for p in q)):
        n=unit(cross(sub(q[1],q[0]),sub(q[2],q[0]))); lum=abs(dot(n,L))
        out.append(poly([proj(p) for p in q],mix(mix(t["b"],"#000000",0.4),t["c"],lum),t["fg"],2))
    return "".join(out)
# ---- surfaces ----
def surface(fn,nu,nv,ax=0.95,ay=0.5,closed_u=False,r=420):
    def m(t):
        G=[[fn(i/nu,j/nv) for j in range(nv+1)] for i in range(nu+1)]
        k=r/max(math.sqrt(dot(p,p)) for row in G for p in row)
        G=[[rot(tuple(c*k for c in p),ax,ay) for p in row] for row in G]; segs=[]
        for i in range(nu+1):
            for j in range(nv+1):
                if i<nu: segs.append((G[i][j],G[i+1][j],t["a"]))
                if j<nv: segs.append((G[i][j],G[i][j+1],t["b"]))
        return "".join(line(proj(p),proj(q),c,2.4,round(0.3+0.65*min(1,max(0,(p[2]+q[2])/(2*r)+0.5)),2)) for p,q,c in sorted(segs,key=lambda s:s[0][2]+s[1][2]))
    return m
torus=surface(lambda u,v:((2+0.8*math.cos(TAU*v))*math.cos(TAU*u),0.8*math.sin(TAU*v),(2+0.8*math.cos(TAU*v))*math.sin(TAU*u)),44,18,0.7,0)
def _mob(u,v):
    a=TAU*u; w=(v-0.5)*1.1; return ((2+w*math.cos(a/2))*math.cos(a),w*math.sin(a/2),(2+w*math.cos(a/2))*math.sin(a))
mobius=surface(_mob,72,8,0.65,0.3)
saddle=surface(lambda u,v:(u*2-1,((u*2-1)**2-(v*2-1)**2)*0.6,v*2-1),22,22,0.55,0.6)
sphere=surface(lambda u,v:(math.sin(math.pi*v)*math.cos(TAU*u),math.cos(math.pi*v),math.sin(math.pi*v)*math.sin(TAU*u)),28,16,0.4,0.2)
waves=surface(lambda u,v:(u*4-2,0.45*math.cos(3*math.hypot(u*4-2,v*4-2)),v*4-2),34,34,0.6,0.7)
def hyperboloid(t):
    out=[]; n=40; k=250
    for tw,col in ((2.2,t["a"]),(-2.2,t["b"])):
        for i in range(n):
            a=TAU*i/n; p=(math.cos(a)*k,-k*1.3,math.sin(a)*k); q=(math.cos(a+tw)*k,k*1.3,math.sin(a+tw)*k)
            out.append(line(proj(rot(p,0.3,0)),proj(rot(q,0.3,0)),col,2,0.75))
    for y in (-k*1.3,k*1.3): out.append(path([proj(rot((math.cos(TAU*i/80)*k,y,math.sin(TAU*i/80)*k),0.3,0)) for i in range(81)],t["fg"],3))
    return "".join(out)
# ---- curves, fractals ----
def golden(t):
    fib=[1,1,2,3,5,8,13,21]; x0=y0=0; x1=y1=1; boxes=[(0,0,1,0)]
    for i,s in enumerate(fib[1:],1):
        side=i%4
        if side==1: bx,by=x1,y0
        elif side==2: bx,by=x1-s,y1
        elif side==3: bx,by=x0-s,y1-s
        else: bx,by=x0,y0-s
        boxes.append((bx,by,s,side)); x0,y0,x1,y1=min(x0,bx),min(y0,by),max(x1,bx+s),max(y1,by+s)
    k=900/max(x1-x0,y1-y0); ox=500-(x0+x1)/2*k; oy=500+(y0+y1)/2*k; S=lambda x,y:(ox+x*k,oy-y*k)
    out=[rect(*S(x,y+s),s*k,s*k,mix(t["b"],t["a"],i/8),t["fg"],2,0.16) for i,(x,y,s,_) in enumerate(boxes)]
    arcs=[]
    for i,(x,y,s,side) in enumerate(boxes):
        c,a0={1:((x,y+s),270),2:((x,y),0),3:((x+s,y),90),0:((x+s,y+s),180)}[side]
        arcs+= [S(c[0]+s*math.cos(math.radians(a0+d*4.5)),c[1]+s*math.sin(math.radians(a0+d*4.5))) for d in range(21)]
    return "".join(out)+path(arcs,t["a"],7)
def phyllo(t):
    out=[]
    for i in range(1,520):
        r=19.5*math.sqrt(i); a=i*TAU/PHI**2
        out.append(circ((500+r*math.cos(a),500+r*math.sin(a)),3+i/70,mix(t["c"],t["a"],i/520)))
    return "".join(out)
def koch(t):
    def k(p,q,d):
        if d==0: return [p]
        dx,dy=(q[0]-p[0])/3,(q[1]-p[1])/3; a=(p[0]+dx,p[1]+dy); b=(p[0]+2*dx,p[1]+2*dy)
        c,s=0.5,math.sqrt(3)/2; m=(a[0]+dx*c+dy*s,a[1]-dx*s+dy*c)
        return k(p,a,d-1)+k(a,m,d-1)+k(m,b,d-1)+k(b,q,d-1)
    out=""
    for i,r in enumerate((430,300,190)):
        V=[(500+r*math.cos(math.radians(a)),500+r*math.sin(math.radians(a))) for a in (-90,30,150)]
        P=[p for j in range(3) for p in k(V[j],V[(j+1)%3],4)]
        out+=path(P,[t["a"],t["b"],t["c"]][i],3,1,True)
    return out
def sierpinski(t):
    out=[]
    def s(a,b,c,d,h):
        if d==0: out.append(poly([a,b,c],mix(t["a"],t["b"],h))); return
        m=lambda p,q:((p[0]+q[0])/2,(p[1]+q[1])/2); ab,bc,ca=m(a,b),m(b,c),m(c,a)
        s(a,ab,ca,d-1,h); s(ab,b,bc,d-1,min(1,h+0.5**(7-d))); s(ca,bc,c,d-1,min(1,h+0.25**(7-d)*2))
    s((500,70),(70,815),(930,815),6,0); return "".join(out)
def dragon(t):
    turns=[]
    for _ in range(12): turns=turns+[1]+[-x for x in reversed(turns)]
    p=(0,0); d=(1,0); P=[p]
    for u in turns+[1]:
        p=(p[0]+d[0],p[1]+d[1]); P.append(p); d=(-d[1]*u,d[0]*u)
    xs,ys=zip(*P); k=880/max(max(xs)-min(xs),max(ys)-min(ys))
    Q=[(500+(x-(max(xs)+min(xs))/2)*k,500+(y-(max(ys)+min(ys))/2)*k) for x,y in P]; n=len(Q)//8
    return "".join(path(Q[i*n:(i+1)*n+1],mix(t["a"],t["c"],i/7),4) for i in range(8))+path(Q[8*n:],t["c"],4)
def pytree(t):
    out=[]
    def sq(p,q,d):
        dx,dy=q[0]-p[0],q[1]-p[1]; c=(q[0]+dy,q[1]-dx); e=(p[0]+dy,p[1]-dx)
        out.append(poly([p,q,c,e],mix(t["b"],t["a"],d/9),t["bg"],1))
        if d<9:
            a=math.radians(36.87); ux,uy=c[0]-e[0],c[1]-e[1]; k=math.cos(a)
            apex=(e[0]+k*(ux*math.cos(a)+uy*math.sin(a)),e[1]+k*(-ux*math.sin(a)+uy*math.cos(a)))
            sq(e,apex,d+1); sq(apex,c,d+1)
    sq((470,890),(610,890),0); return "".join(out)
def curve(fn,n,col,w=2.5,op=1): return path([fn(i/n) for i in range(n+1)],col,w,op)
def lissajous(t): return "".join(curve(lambda u:(500+420*math.sin(3*TAU*u+d),500+420*math.sin(4*TAU*u)),600,mix(t["a"],t["c"],i/5),2.5,0.85) for i,d in enumerate(j*0.14 for j in range(6)))
def spiro(t):
    out=""
    for R,r,d,col in ((105,45,70,t["a"]),(96,36,30,t["b"]),(75,30,22,t["c"])):
        g=math.gcd(R,r); n=r//g; k=420/(R-r+d) if d==70 else (300/(R-r+d) if d==30 else 170/(R-r+d))
        out+=curve(lambda u:(500+k*((R-r)*math.cos(TAU*n*u)+d*math.cos((R-r)/r*TAU*n*u)),500+k*((R-r)*math.sin(TAU*n*u)-d*math.sin((R-r)/r*TAU*n*u))),900,col,2.5)
    return out
def rose(t): return "".join(curve(lambda u:(500+r*math.cos(7*TAU*u)*math.cos(TAU*u),500+r*math.cos(7*TAU*u)*math.sin(TAU*u)),900,col,3) for r,col in ((440,t["a"]),(300,t["b"]),(170,t["c"])))
# ---- Euclidean constructions (exact) ----
def pythagoras(t):
    u=72; A_=(320,600); B=(320+4*u,600); C=(320,600-3*u)  # right angle at A, legs 4 and 3
    def square(p,q,other,col,n):
        dx,dy=q[0]-p[0],q[1]-p[1]; nx,ny=-dy,dx
        if nx*(other[0]-p[0])+ny*(other[1]-p[1])>0: nx,ny=-nx,-ny
        r=(q[0]+nx,q[1]+ny); s=(p[0]+nx,p[1]+ny); g=poly([p,q,r,s],col,col,3,0.18)
        for i in range(1,n):
            a=i/n; g+=line((p[0]+dx*a,p[1]+dy*a),(s[0]+dx*a,s[1]+dy*a),col,1.5,0.7)+line((p[0]+nx*a,p[1]+ny*a),(q[0]+nx*a,q[1]+ny*a),col,1.5,0.7)
        return g
    return square(A_,B,C,t["a"],4)+square(C,A_,B,t["b"],3)+square(B,C,A_,t["c"],5)+poly([A_,B,C],"none",t["fg"],5)+path([(A_[0]+28,A_[1]),(A_[0]+28,A_[1]-28),(A_[0],A_[1]-28)],t["fg"],3)
def euclid1(t):
    a=(340,590); b=(660,590); c=(500,590-160*math.sqrt(3))
    return circ(a,320,stroke=t["b"],w=3)+circ(b,320,stroke=t["c"],w=3)+poly([a,b,c],t["a"],t["fg"],5,0.2)+"".join(circ(p,10,t["fg"]) for p in (a,b,c))
def flower(t):
    r=150; C=[(500,500)]+[(500+r*math.cos(TAU*i/6),500+r*math.sin(TAU*i/6)) for i in range(6)]
    C+=[(500+2*r*math.cos(TAU*i/6),500+2*r*math.sin(TAU*i/6)) for i in range(6)]+[(500+math.sqrt(3)*r*math.cos(TAU*i/6+TAU/12),500+math.sqrt(3)*r*math.sin(TAU*i/6+TAU/12)) for i in range(6)]
    return "".join(circ(p,r,stroke=t["a"] if i<7 else t["b"],w=2.5) for i,p in enumerate(C))+circ((500,500),450,stroke=t["fg"],w=5)+poly(C[1:7],"none",t["c"],4)
def ellipse(t):
    a,b=420,270; c=math.sqrt(a*a-b*b); F1=(500-c,500); F2=(500+c,500)
    out=f'<ellipse cx="500" cy="500" rx="{a}" ry="{b}" fill="{t["b"]}" fill-opacity="0.12" stroke="{t["fg"]}" stroke-width="4"/>'
    for i,d in enumerate((35,75,120,200,245,300)):
        p=(500+a*math.cos(math.radians(d)),500+b*math.sin(math.radians(d))); col=[t["a"],t["c"],t["b"]][i%3]
        out+=line(F1,p,col,2.5)+line(p,F2,col,2.5)+circ(p,9,col)
    return out+circ(F1,13,t["fg"])+circ(F2,13,t["fg"])
def thales(t):
    O=(500,620); r=400; A_=(100,620); B=(900,620); out=path([(O[0]+r*math.cos(math.radians(d)),O[1]-r*math.sin(math.radians(d))) for d in range(0,181,3)],t["fg"],4)+line(A_,B,t["fg"],4)
    for d,col in ((40,t["a"]),(75,t["b"]),(125,t["c"])):
        P=(O[0]+r*math.cos(math.radians(d)),O[1]-r*math.sin(math.radians(d)))
        u=unit((A_[0]-P[0],A_[1]-P[1],0)); v=unit((B[0]-P[0],B[1]-P[1],0))
        out+=path([A_,P,B],col,3.5)+path([(P[0]+30*u[0],P[1]+30*u[1]),(P[0]+30*(u[0]+v[0]),P[1]+30*(u[1]+v[1])),(P[0]+30*v[0],P[1]+30*v[1])],col,3)+circ(P,10,col)
    return out+circ(O,9,t["fg"])
def ninepoint(t):
    A_,B,C=(330,170),(120,760),(890,760)
    def cc(p,q,r):
        d=2*(p[0]*(q[1]-r[1])+q[0]*(r[1]-p[1])+r[0]*(p[1]-q[1])); s=[x*x+y*y for x,y in (p,q,r)]
        return ((s[0]*(q[1]-r[1])+s[1]*(r[1]-p[1])+s[2]*(p[1]-q[1]))/d,(s[0]*(r[0]-q[0])+s[1]*(p[0]-r[0])+s[2]*(q[0]-p[0]))/d)
    mid=lambda p,q:((p[0]+q[0])/2,(p[1]+q[1])/2)
    def foot(p,q,r):
        dx,dy=r[0]-q[0],r[1]-q[1]; k=((p[0]-q[0])*dx+(p[1]-q[1])*dy)/(dx*dx+dy*dy); return (q[0]+k*dx,q[1]+k*dy)
    M=[mid(A_,B),mid(B,C),mid(C,A_)]; Ft=[foot(A_,B,C),foot(B,C,A_),foot(C,A_,B)]; O=cc(A_,B,C); H=(A_[0]+B[0]+C[0]-2*O[0],A_[1]+B[1]+C[1]-2*O[1]); E=[mid(v,H) for v in (A_,B,C)]
    N=cc(*M); R=math.dist(N,M[0]); assert all(abs(math.dist(N,p)-R)<1e-6 for p in M+Ft+E)
    out=poly([A_,B,C],"none",t["fg"],4)+"".join(line(v,p,t["dim"],2.5) for v,p in zip((A_,B,C),Ft))+circ(N,R,t["a"],t["a"],4,1).replace('opacity="1"','fill-opacity="0.12"')
    return out+"".join(circ(p,11,t[k]) for P_,k in ((M,"b"),(Ft,"c"),(E,"a")) for p in P_)
def hexes(t):
    r=62; w=math.sqrt(3)*r; out=""
    for j in range(-5,6):
        for i in range(-6,7):
            c=(500+i*w+(j%2)*w/2,500+j*1.5*r)
            if math.dist(c,(500,500))>440: continue
            v=[(c[0]+r*math.cos(TAU*k/6+TAU/12),c[1]+r*math.sin(TAU*k/6+TAU/12)) for k in range(6)]
            for k,col in ((0,"a"),(2,"b"),(4,"c")):  # rhombille: three rhombi read as a cube
                out+=poly([c,v[(k+3)%6],v[(k+4)%6],v[(k+5)%6]],t[col],t["bg"],2,round(0.95-math.dist(c,(500,500))/900,2))
    return out
def octsq(t):
    s=80; d=s*(1+math.sqrt(2)); out=""
    for j in range(-2,3):
        for i in range(-2,3):
            c=(500+i*d,500+j*d); h=d/2; q=s/2
            out+=poly([(c[0]-q,c[1]-h),(c[0]+q,c[1]-h),(c[0]+h,c[1]-q),(c[0]+h,c[1]+q),(c[0]+q,c[1]+h),(c[0]-q,c[1]+h),(c[0]-h,c[1]+q),(c[0]-h,c[1]-q)],mix(t["b"],t["a"],(i+j+4)/8),t["fg"],2.5,0.3)
            if i<2 and j<2: out+=poly([(c[0]+h,c[1]+q),(c[0]+h+q,c[1]+h),(c[0]+h,c[1]+d-q),(c[0]+h-q,c[1]+h)],t["c"],t["fg"],2.5,0.85)
    return out
# ================= AI =================
def layers(sizes,x0=120,x1=880):
    return [[(x0+(x1-x0)*i/(len(sizes)-1),500+(j-(n-1)/2)*min(120,800/max(sizes))) for j in range(n)] for i,n in enumerate(sizes)]
def net(sizes,seed):
    def m(t):
        r=random.Random(seed); L=layers(sizes); out=""
        for a,b in zip(L,L[1:]):
            for p in a:
                for q in b:
                    w=r.random(); out+=line(p,q,t["a"] if w>0.82 else t["dim"],4 if w>0.82 else 1.5,1 if w>0.82 else 0.6)
        for i,l in enumerate(L):
            for p in l: out+=circ(p,26,t["bg"],[t["a"],t["b"],t["c"]][i%3],5)+circ(p,11,[t["a"],t["b"],t["c"]][i%3],op=round(0.3+0.7*r.random(),2))
        return out
    return m
def attention(t):
    r=random.Random(5); n=12; s=62; o=500-n*s/2; out=""
    for i in range(n):
        row=[r.random()*0.25+(1 if j==i else 0)+(0.8 if j==max(0,i-3) else 0)+(0.5 if j==2 else 0) for j in range(i+1)]
        for j,v in enumerate(row): out+=rect(o+j*s+3,o+i*s+3,s-6,s-6,mix(t["b"],t["a"],min(1,v/1.3)),op=round(min(1,0.12+v/1.3),2),rx=8)
        for j in range(i+1,n): out+=rect(o+j*s+3,o+i*s+3,s-6,s-6,"none",t["dim"],1.5,rx=8)
    for i in range(n): out+=rect(o-48,o+i*s+12,30,s-24,t["c"],rx=6)+rect(o+i*s+12,o+n*s+18,s-24,30,t["c"],rx=6)
    return out
def graph(seed,n=34):
    def m(t):
        r=random.Random(seed); P=[]
        while len(P)<n:
            p=(r.uniform(70,930),r.uniform(70,930))
            if math.dist(p,(500,500))<440 and all(math.dist(p,q)>105 for q in P): P.append(p)
        E={tuple(sorted((i,j))) for i,p in enumerate(P) for j in sorted(range(n),key=lambda j:math.dist(p,P[j]))[1:4]}
        deg=collections.Counter(x for e in E for x in e); out="".join(line(P[i],P[j],t["dim"],2.5) for i,j in sorted(E))
        for i,p in enumerate(P):
            col=[t["a"],t["b"],t["c"]][(p[0]>500)+(p[1]>600)]
            out+=circ(p,8+deg[i]*4,col)+(circ(p,18+deg[i]*4,stroke=col,w=2,op=0.6) if deg[i]>4 else "")
        return out
    return m
def tree(t):
    out=""; lv=[[(500,110)]]
    for d in range(1,5): lv.append([(60+880*(i+0.5)/2**d,110+d*190) for i in range(2**d)])
    pathsel=[0,1,2,5,10]
    for d in range(4):
        for i,p in enumerate(lv[d]):
            for k in (2*i,2*i+1):
                on=pathsel[d]==i and pathsel[d+1]==k; out+=line(p,lv[d+1][k],t["a"] if on else t["dim"],8 if on else 3)
    for d,l in enumerate(lv):
        for i,p in enumerate(l):
            if d==4: out+=rect(p[0]-20,p[1]-20,40,40,t["b"] if i%3 else t["c"],t["a"] if i==pathsel[d] else "none",6,rx=8)
            else: out+=circ(p,30-d*3,t["bg"],t["a"] if i==pathsel[d] else t["fg"],5)
    return out
def descent_path():
    x,y,vx,vy=-330,-250,0,0; P=[(x,y)]
    for _ in range(60):
        vx=0.55*vx-0.055*x; vy=0.55*vy-0.21*y; x+=vx; y+=vy; P.append((x,y))
    c,s=math.cos(0.5),math.sin(0.5); return [(500+a*c-b*s,500+a*s+b*c) for a,b in P]
def descent(t):
    out="".join(f'<ellipse cx="500" cy="500" rx="{i*52}" ry="{i*27}" transform="rotate(28.6 500 500)" fill="{t["b"]}" fill-opacity="0.05" stroke="{mix(t["a"],t["dim"],i/9)}" stroke-width="3"/>' for i in range(9,0,-1))
    P=descent_path(); return out+path(P,t["c"],5)+"".join(circ(p,9,t["c"]) for p in P[:14])+circ(P[0],18,stroke=t["fg"],w=5)+circ((500,500),16,t["fg"])
def clusters(t):
    r=random.Random(11); out=line((80,920),(920,920),t["dim"],3)+line((80,920),(80,80),t["dim"],3)
    for (cx,cy,sx,sy),col in zip(((300,310,75,60),(690,260,60,85),(560,690,110,65),(230,700,55,75)),(t["a"],t["b"],t["c"],t["fg"])):
        out+=circ((cx,cy),max(sx,sy)*2,col,op=0.1)
        for _ in range(70): out+=circ((r.gauss(cx,sx),r.gauss(cy,sy)),r.uniform(6,13),col,op=0.85)
    return out
def spirals(t):
    out=""; r=random.Random(2)
    for gy in range(40):
        for gx in range(40):
            x,y=(gx-19.5)/19.5,(gy-19.5)/19.5; rr=math.hypot(x,y)
            if rr>1: continue
            k=math.sin(math.atan2(y,x)-rr*7.5)>0; out+=rect(500+x*440-10,500+y*440-10,20,20,t["a"] if k else t["b"],op=0.22,rx=4)
    for s,col in ((0,t["a"]),(math.pi,t["b"])):
        for i in range(8,110):
            rr=i/112; th=rr*7.5+s+math.pi/2
            out+=circ((500+440*rr*math.cos(th)+r.gauss(0,6),500+440*rr*math.sin(th)+r.gauss(0,6)),8,col,t["fg"],1.5)
    return out
def chip(t):
    r=random.Random(8); out=""
    for side in range(4):
        for i in range(9):
            s=-160+i*40; d1=r.randint(40,120); bend=(i-4)*r.randint(18,30); d2=r.randint(60,120)
            P=[(s,-190),(s,-190-d1),(s+bend,-190-d1-abs(bend)),(s+bend,-190-d1-abs(bend)-d2)]
            c,sn=round(math.cos(side*TAU/4)),round(math.sin(side*TAU/4)); Q=[(500+x*c-y*sn,500+x*sn+y*c) for x,y in P]
            col=[t["a"],t["b"],t["dim"]][r.randrange(3)]; out+=path(Q,col,5)+circ(Q[-1],9,t["bg"],col,4)
    out+=rect(310,310,380,380,t["bg2"],t["fg"],6,rx=30)+rect(370,370,260,260,t["a"],op=0.16,rx=18)
    for p,q in itertools.product(range(5),repeat=2): out+=rect(385+p*49,385+q*49,35,35,mix(t["b"],t["a"],r.random()),op=round(r.uniform(.35,1),2),rx=7)
    return out
def convolution(t):
    out=""; shape=lambda i,j: 1 if (i in (2,7) and 2<=j<=7) or (j in (2,7) and 2<=i<=7) else 0
    def grid(x,y,n,s,val,col):
        g=""
        for i in range(n):
            for j in range(n):
                v=val(i,j); g+=rect(x+i*s,y+j*s,s-4,s-4,col,t["dim"],1.5,round(0.08+0.92*v,2),5)
        return g
    fm=lambda i,j: min(1,abs(sum((dx)*shape(i+dx+1,j+dy+1) for dx in (-1,0,1) for dy in (-1,0,1)))/3)
    out+=grid(60,300,10,40,shape,t["a"])+rect(60+40,300+40,116,116,"none",t["c"],6)+grid(600,340,8,40,fm,t["b"])
    for p in ((100,340),(216,340),(100,456),(216,456)): out+=line(p,(620+40,360+40),t["c"],2,0.7)
    return out
def pipeline(t):
    out=""; r=random.Random(4)
    for i in range(9):
        y=140+i*90; out+=path([(60,y),(220,y),(400,500),(470,500)],t["dim"],3)
        for k in range(3): out+=rect(70+k*48,y-14,28,28,[t["a"],t["b"],t["c"]][r.randrange(3)],rx=6)
    out+=rect(440,380,240,240,t["bg2"],t["a"],6,rx=40)+net_small(t)
    for i in range(3):
        y=300+i*200; out+=path([(680,500),(740,500),(820,y),(880,y)],t["a"],5)+rect(860,y-45,90,90,[t["a"],t["b"],t["c"]][i],rx=20)
    return out
def net_small(t):
    L=[[(490+i*70,500+(j-(n-1)/2)*55) for j in range(n)] for i,n in enumerate((3,4,2))]
    return "".join(line(p,q,t["dim"],2) for a,b in zip(L,L[1:]) for p in a for q in b)+"".join(circ(p,13,t["c"]) for l in L for p in l)
def loop_rl(t):
    out=""
    for x,col in ((90,t["a"]),(650,t["b"])): out+=rect(x,390,260,220,col,col,6,0.18,40)
    out+=circ((220,500),62,stroke=t["fg"],w=6)+circ((198,490),11,t["fg"])+circ((242,490),11,t["fg"])+path([(195,525),(220,540),(245,525)],t["fg"],6)
    out+="".join(rect(700+i*55,440+j*55,45,45,t["b"] if (i+j)%2 else t["c"],rx=8) for i in range(3) for j in range(3) if not (i==2 and j==0))
    for s,col in ((1,t["a"]),(-1,t["c"])):
        P=[(500-s*280*math.cos(math.pi*k/40),500-s*(130+180*math.sin(math.pi*k/40))) for k in range(41)]
        (x0,y0),(x1,y1)=P[-4],P[-1]; u=unit((x1-x0,y1-y0,0))
        out+=path(P,col,9)+poly([(x1+u[0]*22,y1+u[1]*22),(x1-u[1]*20-u[0]*14,y1+u[0]*20-u[1]*14),(x1+u[1]*20-u[0]*14,y1-u[0]*20-u[1]*14)],col)
    return out
def diffusion(t):
    r=random.Random(9); n=260; out=""
    target=[]
    for i in range(n):
        a=TAU*i/n; x=16*math.sin(a)**3; y=13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a); target.append((x*6.3,-y*6.3))
    clamp=lambda v,m: max(-m,min(m,v))
    noise=[(clamp(r.gauss(0,45),102),clamp(r.gauss(0,75),128)) for _ in range(n)]
    for k in range(4):
        cx=140+k*240; w=(k/3)**0.8
        out+=rect(cx-112,360,224,280,t["bg2"],t["dim"],2,0.7,24)
        out+="".join(circ((cx+a*w+c*(1-w),500+b*w+d*(1-w)),4.5,mix(t["b"],t["a"],w)) for (a,b),(c,d) in zip(target,noise))
        if k<3: out+=path([(cx+108,500),(cx+132,500)],t["fg"],5)
    return out
def tokens(t):
    r=random.Random(13); out=""
    for j in range(9):
        x=70; y=130+j*86
        while True:
            w=r.randint(45,170)
            if x+w>930: break
            col=[t["a"],t["b"],t["c"],t["dim"]][r.randrange(4)]; fade=round(1-max(0,j-5)*0.2,2)
            out+=rect(x,y,w,58,col,col,3,0.28*fade,14)+rect(x+14,y+24,w-28,10,col,op=fade,rx=5); x+=w+12
            if j==8 and x>420: out+=rect(x,y,14,58,t["fg"]); break
    return out
def robot(kind):
    def m(t):
        col=[t["a"],t["b"],t["c"]][kind]; out=line((500,230),(500,130),t["fg"],10)+circ((500,120),28,t["c"] if kind!=2 else t["a"])
        if kind==0: out+=rect(230,230,540,430,col,t["fg"],10,1,120)+rect(300,320,400,210,t["bg"],t["fg"],8,1,90)+circ((410,420),36,t["a"])+circ((590,420),36,t["a"])+path([(450,480),(500,500),(550,480)],t["a"],12)
        elif kind==1: out+=circ((500,450),250,col,t["fg"],10)+rect(320,370,360,130,t["bg"],t["fg"],8,1,65)+circ((500,435),42,t["c"])+circ((500,435),16,t["bg"])+"".join(line((420+i*40,570),(420+i*40,615),t["fg"],10) for i in range(5))
        else: out+=poly([(500,220),(730,340),(700,600),(500,700),(300,600),(270,340)],col,t["fg"],10)+path([(340,400),(470,440)],t["bg"],38)+path([(660,400),(530,440)],t["bg"],38)+rect(420,540,160,44,t["bg"],t["fg"],6,1,22)
        for x in (195,805): out+=rect(x-32,380,64,150,t["dim"],t["fg"],8,1,28)
        return out+rect(420,700,160,60,t["dim"],t["fg"],8,1,12)+path([(230,900),(260,790),(420,750),(580,750),(740,790),(770,900)],t["fg"],10,1,False,col)
    return m
# ================= catalogue of motifs =================
W="wisdom-and-learning"; I="innovation-and-curiosity"; E="excellence-and-achievement"; C="craftsmanship-and-quality"; S="trust-and-stability"
D="dialogue-and-collaboration"; T="teamwork-and-community"; G="growth-and-renewal"; R="creativity-and-arts"; X="transformation-and-change"; L="leadership-and-vision"
GEO=[(n,solid(n),"solids",f"Shaded {n.replace('-',' ')}",[C,S]) for n in SOLIDS]
GEO+=[(n+"-wireframe",wiresolid(n),"solids",f"Wireframe {n.replace('-',' ')}",[I,W]) for n in ("dodecahedron","icosahedron","truncated-icosahedron","icosidodecahedron")]
GEO+=[("stella-octangula",stella,"solids","Stellated octahedron",[E,C]),("torus",torus,"surfaces","Torus mesh",[I,T]),("mobius-strip",mobius,"surfaces","Möbius strip",[X,I]),
 ("saddle",saddle,"surfaces","Saddle surface (hyperbolic paraboloid)",[X,W]),("sphere",sphere,"surfaces","Sphere mesh",[S,T]),("wave-surface",waves,"surfaces","Radial wave surface",[G,I]),
 ("hyperboloid",hyperboloid,"surfaces","Ruled hyperboloid made of straight lines",[C,S]),
 ("golden-spiral",golden,"curves","Fibonacci squares and quarter-circle spiral",[G,E]),("phyllotaxis",phyllo,"curves","Golden-angle seed pattern",[G,T]),
 ("lissajous",lissajous,"curves","Lissajous figures, 3:4",[R,I]),("spirograph",spiro,"curves","Hypotrochoid rosettes",[R,C]),("rose-curves",rose,"curves","Seven-petal rose curves",[R,G]),
 ("koch-snowflake",koch,"fractals","Koch snowflakes",[G,I]),("sierpinski",sierpinski,"fractals","Sierpinski triangle",[G,C]),("dragon-curve",dragon,"fractals","Dragon curve",[X,I]),
 ("pythagoras-tree",pytree,"fractals","Pythagoras tree",[G,T]),
 ("pythagorean-theorem",pythagoras,"constructions","3-4-5 right triangle with unit squares",[W,S]),("equilateral-triangle",euclid1,"constructions","Euclid's first construction",[W,S]),
 ("circle-rosette",flower,"constructions","Hexagonal circle construction",[T,C]),("ellipse-foci",ellipse,"constructions","Ellipse with its two foci",[D,S]),
 ("thales-theorem",thales,"constructions","Right angles in a semicircle",[W,S]),("nine-point-circle",ninepoint,"constructions","Nine-point circle of a triangle",[E,W]),
 ("rhombic-tiling",hexes,"tilings","Rhombille tiling that reads as cubes",[T,C]),("octagon-square-tiling",octsq,"tilings","Truncated square tiling (4.8.8)",[T,S])]
AI=[("neural-network",net((4,7,7,3),1),"models","Feed-forward neural network",[I,T]),("deep-network",net((6,8,8,8,6,2),7),"models","Deeper network",[I,X]),
 ("attention-map",attention,"models","Lower-triangular attention pattern",[I,W]),("convolution",convolution,"models","Filter window and resulting feature map",[I,C]),
 ("decision-tree",tree,"models","Decision tree with one path lit",[L,S]),("diffusion-steps",diffusion,"models","Noise resolving into a shape",[R,X]),
 ("gradient-descent",descent,"learning","Optimiser path across contour lines",[G,E]),("embedding-clusters",clusters,"learning","Points grouped in an embedding space",[D,W]),
 ("decision-boundary",spirals,"learning","Two spirals separated by a classifier",[E,I]),("agent-loop",loop_rl,"learning","Agent and environment feedback loop",[D,G]),
 ("knowledge-graph",graph(3),"data","Linked knowledge graph",[D,W]),("social-graph",graph(21,46),"data","Dense network of connections",[T,D]),
 ("data-pipeline",pipeline,"data","Data streams entering a model and leaving as outputs",[X,S]),("token-stream",tokens,"data","Text as a stream of tokens",[D,I]),
 ("ai-chip",chip,"hardware","Processor with circuit traces",[S,E])]
AI+=[(f"assistant-robot-{i+1}",robot(i),"characters",f"Original robot character {i+1}",[D,T]) for i in range(3)]
# ================= output =================
def svg(w,h,body,defs=""): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{defs}{body}</svg>'
def backdrop(w,h,t):
    d=f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg"]}"/><stop offset="1" stop-color="{t["bg2"]}"/></linearGradient><pattern id="d" width="48" height="48" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.6" fill="{t["dim"]}" fill-opacity="0.5"/></pattern></defs>'
    return d, f'<rect width="{w}" height="{h}" fill="url(#g)"/><rect width="{w}" height="{h}" fill="url(#d)"/>'
def place(body,w,h):
    x,y,s=(880,50,0.98) if w>h else (40,160,1.0); return f'<g transform="translate({x} {y}) scale({s})">{body}</g>'
def spin(name,t,mode):
    V0=fitv(SOLIDS[name]); E=HULLS[name][1]; n=60; frames=[[proj(rot(rot(p,0,TAU*k/n),0.45,0)) for p in V0] for k in range(n+1)]
    an=lambda at,vals: f'<animate attributeName="{at}" values="{";".join(f(v) for v in vals)}" dur="14s" repeatCount="indefinite"/>'
    out=""
    for i,j in E:
        out+=f'<line stroke="{t["a"]}" stroke-width="3.5" stroke-linecap="round">'+an("x1",[F[i][0] for F in frames])+an("y1",[F[i][1] for F in frames])+an("x2",[F[j][0] for F in frames])+an("y2",[F[j][1] for F in frames])+"</line>"
    for i in range(len(V0)): out+=f'<circle r="7" fill="{t["c"]}">'+an("cx",[F[i][0] for F in frames])+an("cy",[F[i][1] for F in frames])+"</circle>"
    return out
def pulses(t):
    r=random.Random(31); L=layers((4,7,7,3)); out=net((4,7,7,3),1)(t)
    for k in range(34):
        route=[r.choice(l) for l in L]; d="M"+" L".join(f"{f(x)} {f(y)}" for x,y in route); b=round(r.uniform(0,3),2)
        out+=f'<circle r="9" fill="{[t["a"],t["c"],t["fg"]][k%3]}" opacity="0"><animateMotion path="{d}" dur="3s" begin="{b}s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.08;0.92;1" dur="3s" begin="{b}s" repeatCount="indefinite"/></circle>'
    return out
def graphloop(t):
    r=random.Random(5); out=graph(3)(t)
    for k in range(14): out+=circ((r.uniform(150,850),r.uniform(150,850)),10,stroke=t["a"],w=4,op=0,inner=f'<animate attributeName="r" values="10;70" dur="4s" begin="{k*0.29:.2f}s" repeatCount="indefinite"/><animate attributeName="opacity" values="0.9;0" dur="4s" begin="{k*0.29:.2f}s" repeatCount="indefinite"/>')
    return out
def descentloop(t):
    P=descent_path(); d="M"+" L".join(f"{f(x)} {f(y)}" for x,y in P)
    return descent(t)+f'<circle r="22" fill="{t["a"]}" stroke="{t["fg"]}" stroke-width="4"><animateMotion path="{d}" dur="5s" repeatCount="indefinite"/></circle>'
def attnloop(t):
    n=12; s=62; o=500-n*s/2
    return attention(t)+f'<rect x="{o}" y="{o}" width="{n*s}" height="{s}" fill="none" stroke="{t["fg"]}" stroke-width="6" rx="10"><animate attributeName="y" values="{";".join(str(o+i*s) for i in range(n))}" calcMode="discrete" dur="6s" repeatCount="indefinite"/></rect>'
def turning(m,dur): return lambda t: f'<g>{m(t)}<animateTransform attributeName="transform" type="rotate" from="0 500 500" to="360 500 500" dur="{dur}s" repeatCount="indefinite"/></g>'
def drawing(t):
    body=golden(t); body=body.replace('stroke-linecap="round" />','stroke-linecap="round" pathLength="100" stroke-dasharray="100"><animate attributeName="stroke-dashoffset" values="100;0;0" keyTimes="0;0.75;1" dur="7s" repeatCount="indefinite"/></path>'); return body
LOOPS={"ai":[("network-signals",pulses,"Signals travelling through a network",[I,T]),("graph-ripples",graphloop,"Ripples across a knowledge graph",[D,W]),
              ("descent-run",descentloop,"A point following the optimiser path",[G,E]),("attention-scan",attnloop,"A scan moving down an attention pattern",[I,W])],
 "geometry":[("spin-"+n,(lambda n:lambda t:spin(n,t,0))(n),f"Rotating {n.replace('-',' ')}",[I,C]) for n in ("cube","dodecahedron","icosahedron","truncated-icosahedron")]+
   [("turning-phyllotaxis",turning(phyllo,40),"Slowly turning seed pattern",[G,T]),("turning-rosette",turning(flower,60),"Slowly turning circle construction",[T,C]),("drawing-spiral",drawing,"Golden spiral drawing itself",[G,E])]}
THEMES=list(TH)
index=[]
def write(kit,sub_,name,theme,content,desc,values,use,topic):
    d=f"{A}/{kit}_kit/{sub_}"; os.makedirs(d,exist_ok=True); fn=f"{name}--{theme}.svg"
    open(f"{d}/{fn}","w",encoding="utf-8").write(content)
    index.append(dict(kit=kit,file=f"{sub_}/{fn}",name=name,type=sub_,topic=topic,theme=theme,description=desc,culture_values=values,suggested_use=use,origin="original artwork generated by tools/aigeo_kit.py"))
for kit,items in ((("geometry",GEO),("ai",AI)) if __name__=="__main__" else ()):
    shutil.rmtree(f"{A}/{kit}_kit",ignore_errors=True); index.clear()
    for k,(name,m,topic,desc,values) in enumerate(items):
        for th in ("ink","paper"):
            write(kit,"elements",name,th,svg(1000,1000,m(TH[th])),desc,values,"transparent layer for "+("dark" if th=="ink" else "light")+" backgrounds",topic)
        for sub_,(w,h),step in (("desktop",(1920,1080),0),("mobile",(1080,1920),1)):
            th=THEMES[(k+step)%4]; t=TH[th]; defs,bg=backdrop(w,h,t)
            write(kit,sub_,name,th,svg(w,h,bg+place(m(t),w,h),defs),desc,values,"login screen: art right, form left" if w>h else "mobile: art top, form bottom",topic)
    for k,(name,m,desc,values) in enumerate(LOOPS[kit]):
        th=("ink","lime","blueprint","paper")[k%4]; t=TH[th]; defs,bg=backdrop(1920,1080,t)
        write(kit,"loops",name,th,svg(1920,1080,bg+place(m(t),1920,1080),defs),desc,values,"animated login background",name)
    json.dump(index,open(f"{A}/{kit}_kit/kit.json","w"),indent=1,ensure_ascii=False)
    with open(f"{A}/{kit}_kit/kit.csv","w",newline="",encoding="utf-8") as fh:
        wr=csv.DictWriter(fh,fieldnames=list(index[0])); wr.writeheader()
        for r in index: wr.writerow({k:";".join(v) if isinstance(v,list) else v for k,v in r.items()})
    print(kit,len(index),dict(collections.Counter(r["type"] for r in index)))
