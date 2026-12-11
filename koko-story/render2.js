const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const out=process.argv[2];fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/products.html');await p.evaluate(()=>document.fonts.ready);
const FPS=30,D=await p.evaluate(()=>TOTAL);for(let i=0;i<FPS*D;i++){await p.evaluate(t=>render(t),i/FPS);
await p.screenshot({path:`${out}/f${String(i).padStart(4,'0')}.png`});}
await b.close()})();
