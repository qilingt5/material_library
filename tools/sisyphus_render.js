// WebP exports of a kit folder that has a kit.json. usage: [KIT=detective_kit] node tools/sisyphus_render.js [name-filter]   (default kit: sisyphus_kit; stills run four at a time, loops need Python with Pillow: set PYTHON if it is not python3)
const {chromium}=require('playwright'); const fs=require('fs'), path=require('path'), os=require('os'), {spawn}=require('child_process');
const K=path.join(__dirname,'..','assets',process.env.KIT||'sisyphus_kit'), filt=process.argv[2]||'', FPS=12.5;
const SIZE={elements:[0.9,0.9],parts:[1,0.88],scholars:[0.9,0.9],ideas:[0.9,0.88],charts:[0.9,0.9],story:[1,0.88],casebook:[1,0.88],chapters:[1,0.88],plates:[1,0.88],moments:[0.9,0.86],friezes:[0.6,0.86],hours:[1,0.88],dwellings:[1,0.88],eras:[0.9,0.88],people:[0.9,0.9],cards:[0.9,0.88],cipher:[1,0.9],scenes:[1,0.86],posters:[0.8,0.86],patterns:[1,0.88]};
// Every frame is a key frame: with difference frames libwebp skips small changes, and slow fades in the sky turn into blocks.
const ENCODE=`
import sys,glob
from PIL import Image
d,out,ms,q=sys.argv[1:]; F=[Image.open(p) for p in sorted(glob.glob(d+"/*.png"))]
if F[0].mode=="RGBA" and F[0].getextrema()[3][0]==255: F=[f.convert("RGB") for f in F]
F[0].save(out,save_all=True,append_images=F[1:],duration=int(float(ms)),loop=0,quality=int(q),method=4,kmin=0,kmax=1)
`;
(async()=>{ const index=JSON.parse(fs.readFileSync(path.join(K,'kit.json'))), b=await chromium.launch(); const jobs=index.filter(r=>r.file.endsWith('.svg')&&r.file.includes(filt)); let n=0;
 const stills=jobs.filter(r=>r.type!=='loops'), loops=jobs.filter(r=>r.type==='loops');
 await Promise.all([0,1,2,3].map(async()=>{ const p=await b.newPage(); await p.setContent('<canvas></canvas>');
  for(let r;(r=stills.shift());){ const [s,q]=SIZE[r.type], k=r.name==='the-story'?0.7:r.name==='three-threads-timeline'?1:s;
   const data=await p.evaluate(async([src,w,h,q])=>{const im=new Image(); im.src='data:image/svg+xml;base64,'+src; await im.decode(); const c=document.createElement('canvas'); c.width=w; c.height=h; c.getContext('2d').drawImage(im,0,0,w,h); return c.toDataURL('image/webp',q);},
     [fs.readFileSync(path.join(K,r.file)).toString('base64'),Math.round(r.width*k),Math.round(r.height*k),q]);
   r.webp=r.file.replace(/\.svg$/,'.webp'); fs.writeFileSync(path.join(K,r.webp),Buffer.from(data.split(',')[1],'base64')); n++; } }));
 await Promise.all(loops.map(async r=>{ const w=r.width===800?400:960, h=Math.round(w*r.height/r.width), dir=fs.mkdtempSync(path.join(os.tmpdir(),'loop-')), src=fs.readFileSync(path.join(K,r.file),'utf8'), sec=+src.match(/dur="(\d+)s"/)[1];
  const p=await b.newPage({viewport:{width:w,height:h}}); await p.setContent(`<style>html,body{margin:0;background:transparent}svg{width:${w}px;height:${h}px;display:block}</style>`+src); await p.evaluate(()=>document.querySelector('svg').pauseAnimations());
  for(let i=0;i<sec*FPS;i++){ await p.evaluate(t=>document.querySelector('svg').setCurrentTime(t),(i+0.5)/FPS); await p.screenshot({path:`${dir}/${String(i).padStart(4,'0')}.png`,omitBackground:true}); }
  r.webp=r.file.replace(/\.svg$/,'.webp'); r.seconds=sec;
  const f=spawn(process.env.PYTHON||'python3',['-c',ENCODE,dir,path.join(K,r.webp),String(1000/FPS),r.width===800?'72':'60'],{stdio:'inherit'}); await new Promise((ok,no)=>f.on('close',c=>c?no(new Error('encoder failed: '+r.webp)):ok()));
  fs.rmSync(dir,{recursive:true}); n++; }));
 fs.writeFileSync(path.join(K,'kit.json'),JSON.stringify(index,null,1)); await b.close(); console.log('rendered',n); })();
