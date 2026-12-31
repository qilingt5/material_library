"""Physically based renders for the photography kit (Mitsuba 3, path traced): the same still life under different lights,
the same scene through different lenses, and empty stages. usage: photo_render.py OUTDIR [--draft] [name ...]
These are computer renders made for this library, not photographs."""
import atexit, math, os, shutil, sys, tempfile, numpy as np
import mitsuba as mi
mi.set_variant("llvm_ad_rgb"); mi.set_log_level(mi.LogLevel.Error)
from mitsuba import ScalarTransform4f as T
from PIL import Image
def srgb(h): c=[int(h[i:i+2],16)/255 for i in(1,3,5)]; return [x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4 for x in c]
def rgb(h): return {"type":"rgb","value":srgb(h) if isinstance(h,str) else h}
def matte(h): return {"type":"twosided","bsdf":{"type":"diffuse","reflectance":rgb(h)}}
def satin(h,r=0.25): return {"type":"twosided","bsdf":{"type":"principled","base_color":rgb(h),"roughness":r,"specular":0.5}}
def glaze(h,r=0.06): return {"type":"twosided","bsdf":{"type":"roughplastic","diffuse_reflectance":rgb(h),"alpha":r,"nonlinear":True}}
def metal(m="Au",r=0.18): return {"type":"twosided","bsdf":{"type":"roughconductor","material":m,"alpha":r}}
GLASS={"type":"dielectric","int_ior":1.5}
def tex(arr,ref=None,**k): return {"type":"bitmap","bitmap":mi.Bitmap(arr.astype(np.float32)),"raw":True,"wrap_mode":"mirror",**k}
# ---- surfaces of revolution and other meshes ----
def catmull(P,n=14):
    P=[P[0]]+list(P)+[P[-1]]; out=[]
    for i in range(1,len(P)-2):
        a,b,c,d=(np.array(p,float) for p in P[i-1:i+3])
        for t in np.linspace(0,1,n,endpoint=False): out.append(0.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(out+[P[-1]])
def lathe(name,profile,bsdf,at=(0,0,0),scale=1.0,smooth=True,bump=None,n=160):
    pr=catmull(profile) if smooth else np.array(profile,float); a=np.linspace(0,2*np.pi,n+1); R,A=np.meshgrid(pr[:,0],a,indexing="ij"); Y=np.repeat(pr[:,1:2],n+1,1)
    if bump is not None: R=R*bump(A,Y)
    V=np.stack([R*np.cos(A)*scale+at[0],Y*scale+at[1],R*np.sin(A)*scale+at[2]],-1).reshape(-1,3); m=len(pr); F=[]
    i,j=np.meshgrid(np.arange(m-1),np.arange(n),indexing="ij"); q=i*(n+1)+j; F=np.concatenate([np.stack([q,q+n+1,q+1],-1).reshape(-1,3),np.stack([q+1,q+n+1,q+n+2],-1).reshape(-1,3)])
    N=np.zeros_like(V); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
    for k in range(3): np.add.at(N,F[:,k],fn)
    G=N.reshape(m,n+1,3); G[:,0]+=G[:,-1]; G[:,-1]=G[:,0]; N=G.reshape(-1,3); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
    return ply(name,V,-N,F,bsdf)
TMP=tempfile.mkdtemp(prefix="photo_render_"); atexit.register(shutil.rmtree,TMP,True); _n=[0]
def ply(name,V,N,F,bsdf):
    _n[0]+=1; fn=f"{TMP}/{name}_{_n[0]}.ply"; v=np.concatenate([V,N],1).astype("<f4"); f=np.empty(len(F),dtype=[("n","u1"),("i","<i4",3)]); f["n"]=3; f["i"]=F
    with open(fn,"wb") as o: o.write((f"ply\nformat binary_little_endian 1.0\nelement vertex {len(V)}\n"+"".join(f"property float {c}\n" for c in("x","y","z","nx","ny","nz"))+f"element face {len(F)}\nproperty list uchar int vertex_indices\nend_header\n").encode()); o.write(v.tobytes()); o.write(f.tobytes())
    return {"type":"ply","filename":fn,"bsdf":bsdf}
def box(x,y,z,w,h,d,bsdf,ry=0): return {"type":"cube","to_world":T().translate([x,y+h/2,z]).rotate([0,1,0],ry).scale([w/2,h/2,d/2]),"bsdf":bsdf}
def cyl(name,x,y,z,r,h,bsdf,e=0.012): # cylinder with a softly rounded edge, as real cast or turned objects have
    arc=[(r-e+e*math.sin(t),h-e+e*math.cos(t)) for t in np.linspace(0,math.pi/2,7)]; low=[(r-e+e*math.cos(t),e-e*math.sin(t)) for t in np.linspace(0,math.pi/2,7)]
    return lathe(name,[(1e-4,h),(r*0.5,h)]+arc+low+[(1e-4,0)],bsdf,(x,y,z),smooth=False)
def sphere(x,y,z,r,bsdf): return {"type":"sphere","center":[x,y,z],"radius":r,"bsdf":bsdf}
def sweep(h,depth=3.2,w=14,H=6,r=1.4,floor=0): # seamless paper: floor curving up into the wall
    pr=[(4.5,floor),(-depth+r,floor)]+[(-depth+r-r*math.sin(t),floor+r-r*math.cos(t)) for t in np.linspace(0,math.pi/2,40)]+[(-depth,H)]
    V=np.array([[x,y,z] for z,y in pr for x in(-w/2,w/2)],np.float32); F=np.array([[2*i,2*i+1,2*i+2] for i in range(len(pr)-1)]+[[2*i+1,2*i+3,2*i+2] for i in range(len(pr)-1)],np.uint32)
    N=[]
    for i in range(len(pr)):
        a=np.array(pr[max(0,i-1)]); b=np.array(pr[min(len(pr)-1,i+1)]); d=b-a; d=d/np.linalg.norm(d); N+=[[0,-d[0],d[1]]]*2
    return ply("sweep",V,np.array(N,np.float32),F,matte(h) if isinstance(h,str) else h)
# ---- lights ----
def soft(pos,to,w,h,power,color="#ffffff"): # softbox: a glowing rectangle, seen in reflections as a real one is
    c=np.array(srgb(color))*power; return {"type":"rectangle","to_world":T().look_at(origin=list(pos),target=list(to),up=[0,1,0.01]).scale([w/2,h/2,1]),"emitter":{"type":"area","radiance":{"type":"rgb","value":c.tolist()}}}
def bulb(pos,r,power,color="#ffffff"): c=np.array(srgb(color))*power; return {"type":"sphere","center":list(pos),"radius":r,"emitter":{"type":"area","radiance":{"type":"rgb","value":c.tolist()}}}
def fill(v,color="#ffffff"): return {"type":"constant","radiance":{"type":"rgb","value":(np.array(srgb(color))*v).tolist()}}
def card(pos,to,w,h,refl="#f2f2f2"): return {"type":"rectangle","to_world":T().look_at(origin=list(pos),target=list(to),up=[0,1,0.01]).scale([w/2,h/2,1]),"bsdf":matte(refl)}
def camera(origin,target,fov=28,W=1500,H=1000,ap=0.0,focus=None,spp=64):
    d=dict(type="thinlens" if ap else "perspective",fov=fov,fov_axis="x",to_world=T().look_at(origin=origin,target=target,up=[0,1,0]),film={"type":"hdrfilm","width":W,"height":H,"rfilter":{"type":"box"},"pixel_format":"rgb","component_format":"float32"},sampler={"type":"independent","sample_count":spp})
    if ap: d["aperture_radius"]=ap; d["focus_distance"]=focus or float(np.linalg.norm(np.array(origin)-np.array(target)))
    return d
def film(img,ev=0.0,wb=(1,1,1),grain=0.006,seed=1): # exposure, white balance, a photographic shoulder and fine grain
    x=np.maximum(np.array(img),0)*(2**ev)*np.array(wb); a=x*(2.51*x+0.03)/(x*(2.43*x+0.59)+0.14); a=np.clip(a,0,1); s=np.where(a<=0.0031308,a*12.92,1.055*a**(1/2.4)-0.055)
    g=np.random.default_rng(seed).normal(0,1,s.shape[:2]+(1,)); return Image.fromarray((np.clip(s+g*grain*(1-0.6*s),0,1)*255+0.5).astype(np.uint8))
def render(items,cam,ev=0.0,wb=(1,1,1),seed=1,depth=10,denoise=True,bloom=0.0):
    """Path-trace, then denoise with Intel Open Image Denoise guided by albedo and normals (keeps edges)."""
    cam=dict(cam); cam["film"]=dict(cam["film"],pixel_format="rgb")
    sc={"type":"scene","integrator":{"type":"aov","aovs":"al:albedo,nn:sh_normal","img":{"type":"path","max_depth":depth,"hide_emitters":True}},"sensor":cam}
    for i,o in enumerate(items): sc[f"o{i}"]=o
    a=np.array(mi.render(mi.load_dict(sc),seed=seed)).astype(np.float32); c=np.ascontiguousarray(np.minimum(a[...,:3],24))
    if denoise:
        from pyoidn import denoise as dn
        c=dn(c,albedo=np.ascontiguousarray(np.clip(a[...,3:6],0,1)),normal=np.ascontiguousarray(a[...,6:9]),hdr=True)
    if bloom:
        from scipy.ndimage import gaussian_filter as gf
        r=c.shape[1]/1500; c=c*(1-bloom)+bloom*sum(gf(np.minimum(c,12),(k*r,k*r,0)) for k in(6,22,70))/3
    return film(c,ev,wb,seed=seed)
