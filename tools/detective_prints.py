"""Invented fingerprints as vector paths. usage: detective_prints.py   -> tools/detective_prints.json
Ridges grow from noise under an orientation field (zero-pole model of Sherlock and Monro, 1993), so each print has natural
ridge endings and forks but belongs to nobody. Needs numpy and contourpy; the result is stored, so the kit itself needs neither."""
import json, os, math, numpy as np
from contourpy import contour_generator
W,H,PER=250,320,9.0
Y,X=np.mgrid[0:H,0:W].astype(float)
def field(loops,deltas,arch=None):
    if arch: k,yc=arch; return np.arctan(np.clip(k*np.exp(-((Y-yc)/90)**2),0,9)*np.sin((X-W/2)/W*2*math.pi)*1.0)
    t=np.zeros((H,W))
    for x,y in deltas: t+=0.5*np.arctan2(-(Y-y),X-x)
    for x,y in loops: t-=0.5*np.arctan2(-(Y-y),X-x)
    return t                                                                                              # image y points down
def grow(theta,seed,n=46):
    rnd=np.random.default_rng(seed); im=rnd.normal(0,0.3,(H,W)); B=16; R=13; yy,xx=np.mgrid[-R:R+1,-R:R+1].astype(float); K=[]
    ph,pw=H+2*R,W+2*R
    for b in range(B):
        a=b*math.pi/B; v=-xx*math.sin(a)+yy*math.cos(a); k=np.exp(-(xx**2+yy**2)/(2*4.6**2))*np.cos(2*math.pi*v/PER); k-=k.mean(); k/=np.abs(k).sum(); K.append(np.fft.rfft2(k,(ph,pw)))
    idx=np.mod(np.round(theta/math.pi*B).astype(int),B)
    for _ in range(n):
        F=np.fft.rfft2(im,(ph,pw)); out=np.zeros_like(im)
        for b in range(B): r=np.fft.irfft2(F*K[b],(ph,pw))[R:R+H,R:R+W]; out[idx==b]=r[idx==b]
        im=np.tanh(out*5)
    return im
def outline(im,seed):
    """Ridge areas inside an oval pad, with a few worn spots, as one compound path in a 1000 x 1000 box."""
    rnd=np.random.default_rng(seed+99); r=((X-W/2)/(W*0.44))**2+(np.where(Y<H*0.5,(Y-H*0.5)/(H*0.46),(Y-H*0.5)/(H*0.475)))**2; edge=0.75*np.clip((r-0.80)/0.2,0,3)**1.5
    wear=sum(a*np.exp(-(((X-x)/sx)**2+((Y-y)/sy)**2)) for a,x,y,sx,sy in [(rnd.uniform(0.2,0.55),rnd.uniform(30,W-30),rnd.uniform(30,H-30),rnd.uniform(6,22),rnd.uniform(6,16)) for _ in range(9)])
    g=im-edge-wear+rnd.normal(0,0.05,im.shape); g[0]=g[-1]=-1; g[:,0]=g[:,-1]=-1; P=contour_generator(z=g).lines(0.05); d=""; s=1000/H*0.94; ox=(1000-W*s)/2; oy=30
    for L in P:
        if len(L)<14: continue
        Q=L[:-1][::2]; Q=[(ox+x*s,oy+y*s) for x,y in Q]; n=len(Q); m=lambda i:((Q[i][0]+Q[(i+1)%n][0])/2,(Q[i][1]+Q[(i+1)%n][1])/2)
        a=m(n-1); d+=f"M{a[0]:.0f} {a[1]:.0f}"+"".join(f"Q{Q[i][0]:.0f} {Q[i][1]:.0f} {m(i)[0]:.0f} {m(i)[1]:.0f}" for i in range(n))+"Z"
    return d
def ridges(seed=7,N=288):
    """Seamless 800 x 800 field of ridges: periodic noise, periodic orientation, contours drawn a little past every edge."""
    y,x=np.mgrid[0:N,0:N]*2*math.pi/N; th=0.95*np.sin(x+0.7*np.sin(y))+0.75*np.cos(y+0.8*np.sin(x))+0.3*np.sin(2*x-y); rnd=np.random.default_rng(seed); im=rnd.normal(0,0.3,(N,N)); B=16; c=(np.arange(N)+N//2)%N-N//2; yy,xx=np.meshgrid(c,c,indexing="ij"); K=[]
    for b in range(B): a=b*math.pi/B; v=-xx*math.sin(a)+yy*math.cos(a); k=np.exp(-(xx**2+yy**2)/(2*4.6**2))*np.cos(2*math.pi*v/PER); k-=k.mean(); k/=np.abs(k).sum(); K.append(np.fft.rfft2(k))
    idx=np.mod(np.round(th/math.pi*B).astype(int),B)
    for _ in range(46):
        F=np.fft.rfft2(im); out=np.zeros_like(im)
        for b in range(B): r=np.fft.irfft2(F*K[b],(N,N)); out[idx==b]=r[idx==b]
        im=np.tanh(out*5)
    p=np.pad(im,10,mode="wrap"); p[0]=p[-1]=-1; p[:,0]=p[:,-1]=-1; d=""; s=800/N
    for L in contour_generator(z=p).lines(0.05):
        if len(L)<14: continue
        Q=[((a-10)*s,(b-10)*s) for a,b in L[:-1][::2]]; n=len(Q); m=lambda i:((Q[i][0]+Q[(i+1)%n][0])/2,(Q[i][1]+Q[(i+1)%n][1])/2); a=m(n-1); d+=f"M{a[0]:.1f} {a[1]:.1f}"+"".join(f"Q{Q[i][0]:.1f} {Q[i][1]:.1f} {m(i)[0]:.1f} {m(i)[1]:.1f}" for i in range(n))+"Z"
    return d
KINDS={"loop":dict(loops=[(120,128)],deltas=[(52,236)]),"whorl":dict(loops=[(125,118),(125,152)],deltas=[(38,240),(212,240)]),"double-loop":dict(loops=[(98,122),(152,158)],deltas=[(36,236),(222,252)]),
       "arch":dict(loops=[],deltas=[],arch=(1.0,185)),"tented-arch":dict(loops=[(125,140)],deltas=[(125,205)])}
if __name__=="__main__":
    out={}
    for i,(k,v) in enumerate(KINDS.items()): out[k]=outline(grow(field(**v),40+i),40+i); print(k,len(out[k])//1024,"KB")
    out["ridges"]=ridges(); print("ridges",len(out["ridges"])//1024,"KB")
    json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"detective_prints.json"),"w"))
