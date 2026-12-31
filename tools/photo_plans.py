"""Lighting plans (seen from above) for the twelve set-ups in photo_scenes.py. usage: python tools/photo_plans.py OUTDIR"""
import math, os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from photo_scenes import L
K=62; W,H=900,800; CX,CY=450,370; INK="#2b2a28"; PAPER="#f4f0e8"; GREY="#8d877c"
COL={"panel":"#e9a23b","sun":"#e9a23b","lamp":"#e07b2e","card":"#ffffff","sky":"#7d9cc0"}
def esc(s): return s.replace("&","&amp;")
def text(x,y,s,size=17,fill=INK,anchor="middle",w=400): return f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{w}">{esc(s)}</text>'
def plan(key,title,lights,why):
    o=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica Neue, Arial, sans-serif"><title>{esc(title)}: lighting plan</title><defs><radialGradient id="glow"><stop offset="0" stop-color="#e07b2e" stop-opacity=".55"/><stop offset="1" stop-color="#e07b2e" stop-opacity="0"/></radialGradient></defs><rect width="{W}" height="{H}" fill="{PAPER}"/>']
    gel={"magenta gel":"#ff3fa6","cyan gel":"#25b7ff"}
    o.append(f'<path d="M{CX-265} {CY-222}Q{CX} {CY-242} {CX+265} {CY-222}" fill="none" stroke="{GREY}" stroke-width="7" stroke-linecap="round"/>'); beams=[]; marks=[]
    for kind,x,z,lab in lights:
        x=max(-5,min(5,x)); px,py=CX+x*K,CY+z*K; c=gel.get(lab,COL[kind]); a=math.degrees(math.atan2(CY-py,CX-px)) if (x or z) else 90
        if kind=="sky":
            if x==0 and z==0: marks.append(f'<circle cx="{CX}" cy="{CY}" r="190" fill="{c}" fill-opacity=".13" stroke="{c}" stroke-width="2.5" stroke-dasharray="3 9" stroke-linecap="round"/>'+text(CX,CY-202,lab,17,"#4f6d90"))
            elif z<0: marks.append(f'<rect x="{CX-230}" y="{CY-208}" width="460" height="26" rx="13" fill="{c}" fill-opacity=".25"/>'+text(CX,CY-160,lab,17,"#4f6d90"))
            else: marks.append(f'<circle cx="{px:.0f}" cy="{py:.0f}" r="62" fill="{c}" fill-opacity=".18" stroke="{c}" stroke-width="2.5" stroke-dasharray="3 9" stroke-linecap="round"/>'+text(px+72,py+6,lab,17,"#4f6d90","start"))
            continue
        d=math.hypot(CX-px,CY-py); ux,uy=(CX-px)/d,(CY-py)/d; nx,ny=-uy,ux; h={"panel":52,"card":48,"sun":9,"lamp":7}[kind]; far=d-34; e=58
        if d<120: beams.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="120" fill="url(#glow)"/>')
        else: beams.append(f'<path d="M{px+nx*h:.1f} {py+ny*h:.1f}L{px+ux*far+nx*e:.1f} {py+uy*far+ny*e:.1f}L{px+ux*far-nx*e:.1f} {py+uy*far-ny*e:.1f}L{px-nx*h:.1f} {py-ny*h:.1f}Z" fill="{c if kind!="card" else "#ffffff"}" fill-opacity="{.30 if kind!="card" else .55}"/>')
        if kind in("panel","card"): marks.append(f'<rect x="{-9 if kind=="panel" else -4}" y="{-h}" width="{18 if kind=="panel" else 8}" height="{2*h}" rx="3" fill="{c}" stroke="{INK}" stroke-width="2.5" transform="translate({px:.1f} {py:.1f}) rotate({a:.1f})"/>')
        elif kind=="sun": marks.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="19" fill="{c}" stroke="{INK}" stroke-width="2.5"/>'+"".join(f'<path d="M{px+27*math.cos(t):.1f} {py+27*math.sin(t):.1f}L{px+38*math.cos(t):.1f} {py+38*math.sin(t):.1f}" stroke="{INK}" stroke-width="2.5" stroke-linecap="round"/>' for t in [i*math.pi/4 for i in range(8)]))
        else: marks.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="13" fill="{c}" stroke="{INK}" stroke-width="2.5"/><circle cx="{px:.1f}" cy="{py:.1f}" r="26" fill="none" stroke="{c}" stroke-width="2.5" stroke-opacity=".6"/>')
        if abs(x)<1.2: lx,ly,an=px+(70 if kind!="lamp" else 38),py+(12 if kind!="lamp" else 30),"start"
        else: lx,ly,an=max(120,min(W-120,px)),py+(84 if z>=0 else -70),"middle"
        if kind=="card" and abs(x)<1.2: lx,ly,an=px-78,py+2,"end"
        marks.append(text(lx,ly,lab,17,INK,an))
    o+=beams; o.append("".join(f'<circle cx="{CX+x*K:.0f}" cy="{CY+z*K:.0f}" r="{r}" fill="{f}" stroke="{INK}" stroke-width="2.2"/>' for x,z,r,f in((-.75,-.1,27,"#cfc8ba"),(.02,-.35,19,"#fbf9f4"),(-.2,.42,12,"#cfc8ba"),(.62,.42,9,"#cfc8ba"),(1.35,.12,14,"#fbf9f4")))+f'<rect x="{CX+45}" y="{CY-44}" width="32" height="32" fill="#fbf9f4" stroke="{INK}" stroke-width="2.2" transform="rotate(24 {CX+61} {CY-28})"/>'); o+=marks
    y=CY+4.75*K; o.append(f'<path d="M{CX} {y-24}L{CX-96} {CY+76}M{CX} {y-24}L{CX+96} {CY+76}" stroke="{GREY}" stroke-width="1.6" stroke-dasharray="7 7"/><rect x="{CX-30}" y="{y-4:.0f}" width="60" height="34" rx="5" fill="{INK}"/><rect x="{CX-13}" y="{y-24:.0f}" width="26" height="22" fill="{INK}"/>'+text(CX+44,y+20,"camera",17,INK,"start"))
    o.append(text(40,56,title,30,INK,"start",700)); words=why.split(); lines=[""]
    for w in words:
        if len(lines[-1])+len(w)>92: lines.append("")
        lines[-1]=(lines[-1]+" "+w).strip()
    o+= [text(40,H-26-24*(len(lines)-1-i),l,17,"#5d584f","start") for i,l in enumerate(lines)]; return "".join(o)+"</svg>\n"
if __name__=="__main__":
    out=sys.argv[1]; os.makedirs(out,exist_ok=True)
    for k,(t,li,ev,bg,pl,why) in L.items(): open(f"{out}/{k}.svg","w").write(plan(k,t,pl,why))
    print(len(L),"plans")
