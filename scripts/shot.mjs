import {chromium} from 'playwright'; import http from 'http'; import fs from 'fs'; import path from 'path';
const mt={'.html':'text/html','.js':'text/javascript','.jpg':'image/jpeg','.png':'image/png','.json':'application/json'};
const srv=http.createServer((q,s)=>{const f='site'+(q.url==='/'?'/index.html':q.url.split('?')[0]);if(!fs.existsSync(f)){s.writeHead(404);return s.end()}s.writeHead(200,{'content-type':mt[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(s)}).listen(8123);
const views=(process.argv[2]||'Front left').split('|'),mob=process.argv[3]==='m',W=mob?390:1100,H=mob?800:620;
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:W,height:H},hasTouch:mob,isMobile:mob}); p.setDefaultTimeout(240000);
p.on('console',m=>{if(m.type()!=='log')console.log(m.type(),m.text().slice(0,400))});p.on('pageerror',e=>console.log('PAGEERR',e.message));
await p.route('https://cdn.jsdelivr.net/npm/three@0.187.0/**',r=>{const f='node_modules/three/'+r.request().url().split('three@0.187.0/')[1];r.fulfill({path:f,contentType:'text/javascript'})}); await p.route('https://fonts.*/**',r=>r.abort());
const t=Date.now();if(process.env.NOWASM)await p.addInitScript('window.__noWasm=1');await p.goto('http://localhost:8123/');await p.waitForFunction('window.__m2');console.log('ready',Date.now()-t);
for(const v of views){const [n,...o]=v.split('+');await p.evaluate(([n,o])=>{__m2.goto(n);if(o.includes('d'))__m2.setDoors(1);if(o.includes('h'))__m2.setHood(1);__m2.setLights(!o.includes('x'))},[n,o]);const c0=await p.evaluate('__m2.R.info.render.frame');await p.waitForFunction(c=>__m2.R.info.render.frame>c+(+20),c0+(/[dh]/.test(o.join())||n=='Engine'?70:0));await p.screenshot({path:`work/w_${n.replace(/ /g,'')}${mob?'_m':''}.png`})}
if(process.argv[4]){await p.evaluate(process.argv[4]);}
console.log(JSON.stringify(await p.evaluate('__m2.R.info.memory')));await b.close();srv.close();
