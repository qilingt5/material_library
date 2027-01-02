"""Replace staged low-resolution figures with sharper crops from the article PDF (needs pymupdf and opencv-python-headless).
The staged image is located on the rendered pages by template matching; without a confident match the PMC image is kept.
usage: sf_hires.py stagedir outdir ids.txt"""
import sys, json, os, io, concurrent.futures as cf
import numpy as np, cv2, pymupdf as fitz
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sf_scan import S, B
fitz.TOOLS.mupdf_display_errors(False)
D,O=sys.argv[1:3]; ids=[x for x in open(sys.argv[3]).read().split()]; I=json.load(open(D+"/index.json")); os.makedirs(O,exist_ok=True)
Z=60/72   # search resolution: low is enough to locate a figure and keeps the scan fast
def page(pg,zoom):
    p=pg.get_pixmap(matrix=fitz.Matrix(zoom,zoom),alpha=False); return np.frombuffer(p.samples,np.uint8).reshape(p.height,p.width,3)
def one(k):
    x=I[k]; src=Image.open(f"{D}/{int(k):03d}.jpg").convert("RGB"); g=cv2.cvtColor(np.asarray(src),cv2.COLOR_RGB2GRAY); best=(0,)
    try:
        i=f"{x['pmcid']}.{x['version']}"; r=S.get(f"{B}/{i}/{i}.pdf",timeout=90); r.raise_for_status(); doc=fitz.open(stream=r.content,filetype="pdf")
        for n,pg in enumerate(doc):
            if n>40: break
            P=cv2.cvtColor(page(pg,Z),cv2.COLOR_RGB2GRAY)
            if P.std()<12: continue
            def scan(ws):
                b=(0,)
                for w in ws:
                    w=int(w); h=int(g.shape[0]*w/g.shape[1])
                    if w<55 or w>=P.shape[1] or h>=P.shape[0] or h<30: continue
                    m=cv2.minMaxLoc(cv2.matchTemplate(P,cv2.resize(g,(w,h),interpolation=cv2.INTER_AREA),cv2.TM_CCOEFF_NORMED))
                    if m[1]>b[0]: b=(m[1],n,w,h,m[3])
                return b
            b=scan(np.linspace(.25,.99,26)*P.shape[1])
            if b[0]>.35: b=max(b,scan(np.arange(b[2]-12,b[2]+13,2)),key=lambda t:t[0])
            if b[0]>best[0]: best=b
            if best[0]>.93: break
        if best[0]>=.6:
            _,n,w,h,(px,py)=best; f=3; P=cv2.cvtColor(page(doc[n],Z*f),cv2.COLOR_RGB2GRAY)   # refine at 180 dpi around the coarse hit
            x0,y0=max(px*f-24,0),max(py*f-24,0); Q=P[y0:(py+h)*f+24,x0:(px+w)*f+24]; best=(0,)
            for W in range(w*f-9,w*f+10):
                H=int(round(g.shape[0]*W/g.shape[1]))
                if W>=Q.shape[1] or H>=Q.shape[0]: continue
                m=cv2.minMaxLoc(cv2.matchTemplate(Q,cv2.resize(g,(W,H),interpolation=cv2.INTER_AREA),cv2.TM_CCOEFF_NORMED))
                if m[1]>best[0]: best=(m[1],n,W,H,m[3])
        if best[0]>=.72:
            s,n,w,h,(px,py)=best; k2=Z*f; px+=x0; py+=y0; rect=fitz.Rect(px/k2-2.5,py/k2-2.5,(px+w)/k2+2.5,(py+h)/k2+2.5)&doc[n].rect
            z=min(2200/max(rect.width,rect.height),6); pm=doc[n].get_pixmap(matrix=fitz.Matrix(z,z),clip=rect,alpha=False); im=Image.frombytes("RGB",(pm.width,pm.height),pm.samples)
            im.save(f"{O}/{k}.png"); return k,round(s,3),n+1,im.size,"pdf"
    except Exception as e: err=type(e).__name__+str(e)[:60]
    else: err="no match"
    src.save(f"{O}/{k}.png"); return k,round(float(best[0]),3),None,src.size,err
if __name__=="__main__":
    cv2.setNumThreads(1)
    with cf.ProcessPoolExecutor(4) as ex: R=list(ex.map(one,ids))
    json.dump({r[0]:dict(score=r[1],page=r[2],size=r[3],how=r[4]) for r in R},open(O+"/hires.json","w"),indent=1)
    for r in R: print(*r)
