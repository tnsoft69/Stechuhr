// Erzeugt alle App-Icons (Web, Android, iPhone) aus einer Zeichnung.
// Aufruf: node icon/build-icons.js   (benötigt Playwright/Chromium)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const ROOT=path.join(__dirname,'..'),out=p=>path.join(ROOT,p);
const TN='M238.8 296.1V312.3H195.2V296.1ZM204.4 279.5H226.2V344.6Q226.2 347.4 227.5 348.7Q228.8 350.1 231.8 350.1Q232.9 350.1 234.9 349.8Q237 349.6 237.8 349.3L240.7 365.2Q237 366.2 233.5 366.6Q230.1 367 227 367Q215.9 367 210.2 361.8Q204.4 356.6 204.4 346.6ZM264.8 326.1V366H243V296.1H263.5L263.9 313.8H263Q265.5 305.4 271 300.3Q276.5 295.2 285.7 295.2Q293 295.2 298.5 298.5Q303.9 301.8 306.9 307.7Q309.9 313.6 309.9 321.5V366H288.1V325.8Q288.1 319.9 285.1 316.5Q282.1 313.2 276.7 313.2Q273.2 313.2 270.5 314.7Q267.8 316.2 266.3 319.1Q264.8 322 264.8 326.1Z'; // Buchstaben "tn" (Inter 800) als Pfad
const pt=(cx,cy,r,d)=>[cx+r*Math.sin(d*Math.PI/180),cy-r*Math.cos(d*Math.PI/180)].map(v=>+v.toFixed(1));
const line=(a,b,w,c)=>`<line x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}" stroke="${c}" stroke-width="${w}" stroke-linecap="round"/>`;
const G=(id,a,b,c)=>`<linearGradient id="${id}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${a}"/><stop offset=".55" stop-color="${b}"/><stop offset="1" stop-color="${c}"/></linearGradient>`;
const defs=G('g','#2a63d6','#17409f','#0c2360')+G('r','#6aa8ff','#8fc0ff','#cfe3ff');
const ticks=Array.from({length:12},(_,i)=>i*30).map(d=>line(pt(256,256,d%90?144:136,d),pt(256,256,148,d),d%90?6:11,'#a9ceff')).join('');
const clock=`<circle cx="256" cy="256" r="182" fill="none" stroke="#2a56b5" stroke-width="36"/><path d="M${pt(256,256,182,240)}A182 182 0 0 1 ${pt(256,256,182,60)}" fill="none" stroke="url(#r)" stroke-width="36" stroke-linecap="round"/><circle cx="413.6" cy="165" r="31" fill="#ffb020" stroke="#0f2c73" stroke-width="10"/>${ticks}${line([256,232],pt(256,232,70,-60),24,'#fff')}${line([256,232],pt(256,232,100,60),17,'#fff')}<circle cx="256" cy="232" r="19" fill="#fff"/><path d="${TN}" fill="#fff"/>`;
const svg=(vb,body)=>`<svg xmlns="http://www.w3.org/2000/svg" viewBox="${vb}" role="img" aria-label="tnSoft Stechuhr"><defs>${defs}</defs>${body}</svg>`;
const bg=(rx=0)=>`<rect width="512" height="512" rx="${rx}" fill="url(#g)"/>`;
const rund=svg('0 0 512 512',bg(112)+clock), voll=svg('0 0 512 512',bg()+clock), grund=svg('0 0 512 512',bg());
// Android zeigt von 108dp nur die mittleren 72dp -> Zeichnung (512) auf 72dp setzen
const vorn=svg('-128 -128 768 768',clock), klein=svg('-17 -17 546 546',bg(112)+clock);
(async()=>{
  fs.writeFileSync(out('stechuhr-icon.svg'),rund+'\n');
  const h=fs.readFileSync(out('index.html'),'utf8'),b64=Buffer.from(rund).toString('base64');let n=0;
  fs.writeFileSync(out('index.html'),h.replace(/(<link rel="(?:apple-touch-)?icon" href="data:image\/svg\+xml;base64,)[^"]*"/g,(m,a)=>{n++;return a+b64+'"'}));
  if(n!==2)throw Error('Icon-Links in index.html: '+n+' statt 2');
  const b=await chromium.launch(),p=await b.newPage();
  const png=async(s,px,f,alpha)=>{await p.setViewportSize({width:px,height:px});await p.setContent(`<style>body{margin:0}svg{display:block;width:${px}px;height:${px}px}</style>${s}`);await p.screenshot({path:out(f),omitBackground:alpha})};
  for(const[d,k]of[['m',1],['h',1.5],['xh',2],['xxh',3],['xxxh',4]]){const m=`android/res/mipmap-${d}dpi/ic_launcher`;
    await png(klein,48*k,m+'.png',true);await png(grund,108*k,m+'_background.png',false);await png(vorn,108*k,m+'_foreground.png',true)}
  await png(klein,512,'android/icon/ic_launcher_512.png',true);
  for(const[f,px]of[['apple-touch-icon',180],['icon-192',192],['icon-512',512],['icon_1024',1024]])await png(voll,px,`iphone/icon/${f}.png`,false);
  await b.close();console.log('OK: Icons erzeugt')})();
