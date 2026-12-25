// WebP exports of the Christmas kit. usage: node tools/xmas_render.js [name-filter]
const {chromium}=require('playwright'); const fs=require('fs'); const path=require('path');
const K=path.join(__dirname,'..','assets','christmas_kit'); const filt=process.argv[2]||'';
(async()=>{const index=JSON.parse(fs.readFileSync(path.join(K,'kit.json')));
 const b=await chromium.launch(); const p=await b.newPage(); await p.setContent('<canvas></canvas>');
 let n=0;
 for(const r of index){ if(r.type==='loops'||!r.file.includes(filt)) continue;
  const scale=r.type==='elements'?0.9:(r.type==='cards'?0.8:1);
  const data=await p.evaluate(async([src,w,h,q])=>{const im=new Image(); im.src='data:image/svg+xml;base64,'+src; await im.decode();
    const c=document.createElement('canvas'); c.width=w; c.height=h; c.getContext('2d').drawImage(im,0,0,w,h); return c.toDataURL('image/webp',q);},
    [fs.readFileSync(path.join(K,r.file)).toString('base64'),Math.round(r.width*scale),Math.round(r.height*scale),r.type==='elements'?0.9:0.86]);
  const out=r.file.replace(/\.svg$/,'.webp'); fs.writeFileSync(path.join(K,out),Buffer.from(data.split(',')[1],'base64')); r.webp=out; n++; }
 fs.writeFileSync(path.join(K,'kit.json'),JSON.stringify(index,null,1)); await b.close(); console.log('rendered',n);})();
