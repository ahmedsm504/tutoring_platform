const { chromium } = require('playwright'); const fs=require('fs');
const P=require('path').resolve(__dirname,'..','..');
const font=f=>'data:font/woff2;base64,'+fs.readFileSync(P+'/static/fonts/'+f).toString('base64');
const items=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const PAL={tajweed:['#0b3b36','#14665c','تجويد'],hifz:['#13235c','#2747d9','حفظ ومراجعة'],kids:['#4a1c4f','#8a3a87','للأطفال'],'quran-life':['#3a2414','#6b4520','حياة مع القرآن'],english:['#10213f','#27508f','Articles in English']};
const star=`<svg viewBox="0 0 40 40" width="40" height="40"><g fill="none" stroke="rgba(243,217,137,.18)" stroke-width="1"><rect x="10" y="10" width="20" height="20"/><rect x="10" y="10" width="20" height="20" transform="rotate(45 20 20)"/></g></svg>`;
const bg='data:image/svg+xml;base64,'+Buffer.from(star.replace('<svg ','<svg xmlns="http://www.w3.org/2000/svg" ')).toString('base64');
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1200,height:630}});
for(const it of items){const [c1,c2,lab]=PAL[it.cat];const en=it.cat==='english';
const html=`<html style="overflow:hidden"><head><style>
@font-face{font-family:K;src:url(${font('noto-kufi-arabic-arabic-700-normal.woff2')});font-weight:700}
@font-face{font-family:P;src:url(${font('ibm-plex-sans-arabic-arabic-400-normal.woff2')})}
@font-face{font-family:L;src:url(${font('ibm-plex-sans-arabic-latin-700-normal.woff2')});font-weight:700}
@font-face{font-family:LR;src:url(${font('ibm-plex-sans-arabic-latin-400-normal.woff2')})}
body{margin:0;width:1200px;height:630px;background:url(${bg}) 0 0/90px 90px,linear-gradient(110deg,${c1},${c2});color:#fff;position:relative;font-family:P,LR}
.t{position:absolute;${en?'left:70px;':'right:70px;'}top:90px;width:690px;direction:${en?'ltr':'rtl'};text-align:${en?'left':'right'}}
.chip{display:inline-block;background:#f3d989;color:#2a1a00;font-family:K,L;font-weight:700;font-size:26px;padding:6px 20px;border-radius:999px}
h1{font-family:K,L;font-weight:700;font-size:${it.title.length>34?52:62}px;line-height:1.45;margin:26px 0 18px}
.line{width:120px;height:3px;background:#f3d989;${en?'':'margin-left:auto;'}}
p{font-size:28px;color:#f0e6cc;margin:24px 0 0}
.m{position:absolute;${en?'right:80px;':'left:80px;'}top:140px;width:350px;height:350px;border-radius:50%;border:3px solid #f3d989;display:grid;place-items:center;background:rgba(0,0,0,.25)}
.m svg{position:absolute}
.g{font-family:K;font-size:150px;color:#f3d989;line-height:1}
.u{position:absolute;${en?'left:70px;':'right:70px;'}bottom:26px;font-family:L;font-weight:700;font-size:24px;color:#f3d989}
</style></head><body>
<div class="m"><svg width="300" height="300" viewBox="0 0 300 300"><g fill="none" stroke="#f3d989" stroke-width="3"><rect x="60" y="60" width="180" height="180"/><rect x="60" y="60" width="180" height="180" transform="rotate(45 150 150)"/></g></svg><span class="g">${it.glyph}</span></div>
<div class="t"><span class="chip">${lab}</span><h1>${it.title}</h1><div class="line"></div><p>${en?'Al-Agmi Quran Academy blog':'مدونة مؤسسة العجمي لتحفيظ القرآن الكريم'}</p></div>
<div class="u">alagme.com</div></body></html>`;
await pg.setContent(html);await pg.waitForTimeout(250);await pg.screenshot({path:P+'/static/images/blog/'+it.slug+'.jpg',type:'jpeg',quality:85});}
await b.close();})();
// thumbnails: python3 tools/content/thumbs.py <slug> [slug...]
