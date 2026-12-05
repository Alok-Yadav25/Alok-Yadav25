/** Verify GitHub's sanitized GFM and production CSS without publishing changes. */
import {chromium} from 'playwright';
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const qa=path.join(root,'.local/qa');
const args=process.argv.slice(2);
const renderedPath=args.includes('--markdown-html')?args[args.indexOf('--markdown-html')+1]:path.join(qa,'rendered-readme.html');
const rendered=await fs.readFile(renderedPath,'utf8');
// The Markdown API omits the heading permalinks added by GitHub's page renderer.
// Emulate these known, plain-ASCII heading IDs for the local review only.
const withHeadingIds=rendered.replace(/<h2([^>]*)>([^<]+)<\/h2>/g,(_,attrs,label)=>`<h2${attrs} id="user-content-${label.toLowerCase().trim().replaceAll(' ','-')}">${label}</h2>`);
const config=JSON.parse(await fs.readFile(path.join(root,'profile.config.json'),'utf8'));
await fs.mkdir(qa,{recursive:true});await fs.mkdir(path.join(root,'docs/previews'),{recursive:true});
const browser=await chromium.launch({headless:true});
const context=await browser.newContext({viewport:{width:1440,height:1100},colorScheme:'dark'});
const page=await context.newPage();
const failures=[];const results=[];
const remoteAssetRoot='https://github.com/Alok-Yadav25/Alok-Yadav25/raw/main/assets/profile/';
await page.route('**/Alok-Yadav25/Alok-Yadav25/raw/**',async route=>{
 const tail=new URL(route.request().url()).pathname.split('/assets/profile/')[1];
 if(!tail)return route.continue();
 const asset=path.resolve(root,'assets/profile',tail);
 if(!asset.startsWith(path.join(root,'assets/profile')+path.sep))return route.abort();
 try{await fs.access(asset);}catch{return route.continue();}
 await route.fulfill({path:asset,contentType:'image/svg+xml'});
});
try{
 await page.goto('https://github.com/Alok-Yadav25',{waitUntil:'domcontentloaded',timeout:60000});
 const productionHeadingAnchors=await page.locator('.markdown-body h2,.markdown-body h3').evaluateAll(es=>es.map(e=>({label:e.textContent,id:e.querySelector('a')?.id,href:e.querySelector('a')?.getAttribute('href')})));
 const cssLinks=await page.locator('link[rel="stylesheet"]').evaluateAll(es=>es.map(e=>e.href).filter(u=>typeof u==='string'&&u.startsWith('https://')));
 const css=[];
 for(const url of cssLinks){const r=await context.request.get(url);if(r.ok())css.push(await r.text());}
 await fs.writeFile(path.join(qa,'github.css'),css.join('\n'));
 const previewHtml='<!doctype html><html lang="en" data-color-mode="auto" data-light-theme="light" data-dark-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Alok — Profile redesign preview</title><link rel="stylesheet" href="qa/github.css"><style>body{padding:24px 16px}article{max-width:846px;margin:auto} @media(max-width:600px){body{padding:16px}}</style></head><body><article class="markdown-body">'+withHeadingIds.replaceAll('./assets/profile/','../assets/profile/')+'</article></body></html>';
 await fs.writeFile(path.join(root,'.local/preview.html'),previewHtml);
 const previewPage=await context.newPage();
 await previewPage.goto('file://'+path.join(root,'.local/preview.html'));
 await page.locator('.markdown-body').evaluate((e,{html,assetRoot})=>e.innerHTML=html.replaceAll('./assets/profile/',assetRoot),{html:withHeadingIds,assetRoot:remoteAssetRoot});
 // Sticky GitHub navigation can cover an element screenshot. This only affects the review capture.
 await page.addStyleTag({content:'.js-profile-tab-count-container,.js-sticky,.js-profile-sticky-bar,.UnderlineNav{visibility:hidden!important}'});
 for(const theme of ['dark','light']){
  await page.emulateMedia({colorScheme:theme});
  await page.evaluate(theme=>{document.documentElement.dataset.colorMode=theme},theme);
  for(const width of [320,375,430,768,1024,1440]){
   await page.setViewportSize({width,height:1000});
   await page.waitForFunction(()=>Array.from(document.querySelectorAll('.markdown-body img')).every(e=>e.complete&&e.naturalWidth>0));
   await page.waitForTimeout(180);
   const data=await page.locator('.markdown-body').evaluate(e=>({
     contentWidth:e.clientWidth,
     overflow:document.documentElement.scrollWidth>innerWidth+1,
     images:[...e.querySelectorAll('img')].map(i=>({alt:i.alt,src:i.currentSrc,width:i.clientWidth,href:i.closest('a')?.getAttribute('href')})),
     headings:[...e.querySelectorAll('h2')].map(h=>h.textContent),
     anchors:[...e.querySelectorAll('[id]')].map(e=>e.id)
   }));
   if(data.overflow)failures.push(`${theme}/${width}: horizontal overflow`);
   if(data.images.length!==18)failures.push(`${theme}/${width}: image count`);
   for(const project of [...config.liveProducts,...config.engineeringProjects]){
    const img=data.images.find(i=>i.alt.startsWith(project.title+' —'));
    if(!img||img.href!==(project.website??project.repository))failures.push(`${theme}/${width}: broken card link ${project.id}`);
   }
   for(const anchor of ['user-content-live-products','user-content-engineering-showcase'])if(!data.anchors.includes(anchor))failures.push('Missing local heading anchor '+anchor);
   if(!data.images[0].src.includes(`-${theme}.svg`))failures.push(`${theme}/${width}: theme selection`);
   const screenshot=path.join(qa,`github-${width}-${theme}.png`);
   await previewPage.setViewportSize({width,height:1000});
   await previewPage.emulateMedia({colorScheme:theme});
   await previewPage.evaluate(({theme,contentWidth})=>{document.documentElement.dataset.colorMode=theme;document.querySelector('.markdown-body').style.width=contentWidth+'px'}, {theme,contentWidth:data.contentWidth});
   await previewPage.waitForFunction(()=>Array.from(document.images).every(e=>e.complete&&e.naturalWidth>0));
   await previewPage.locator('.markdown-body').screenshot({path:screenshot});
   if(width===1440)await fs.copyFile(screenshot,path.join(root,`docs/previews/after-desktop-${theme}.png`));
   if(width===375)await fs.copyFile(screenshot,path.join(root,`docs/previews/after-mobile-${theme}.png`));
   results.push({theme,width,contentWidth:data.contentWidth,overflow:data.overflow,loadedImages:data.images.length});
  }
 }
 // Direct SVG inspection finds text outside its viewBox or conflicting card text rows.
 const svgPage=await context.newPage();const svgFiles=[];
 async function walk(dir){for(const item of await fs.readdir(dir,{withFileTypes:true})){const p=path.join(dir,item.name);if(item.isDirectory())await walk(p);else if(p.endsWith('.svg'))svgFiles.push(p);}}
 await walk(path.join(root,'assets/profile'));
 for(const file of svgFiles){
  await svgPage.goto('file://'+file);
  const bad=await svgPage.locator('svg').evaluate(e=>{
   const v=e.viewBox.baseVal;
   return [...e.querySelectorAll('text')].map(n=>{
    const b=n.getBBox(),m=e.getScreenCTM().inverse().multiply(n.getScreenCTM());
    const ps=[[b.x,b.y],[b.x+b.width,b.y],[b.x,b.y+b.height],[b.x+b.width,b.y+b.height]].map(([x,y])=>new DOMPoint(x,y).matrixTransform(m));
    const x=Math.min(...ps.map(p=>p.x)),y=Math.min(...ps.map(p=>p.y)),right=Math.max(...ps.map(p=>p.x)),bottom=Math.max(...ps.map(p=>p.y));
    return {text:n.textContent,x,y,w:right-x,h:bottom-y};
   }).filter(b=>b.x<-.5||b.y<-.5||b.x+b.w>v.width+.5||b.y+b.h>v.height+.5);
  });
  if(bad.length)failures.push({file:path.relative(root,file),clippedText:bad});
  const overlap=await svgPage.locator('svg').evaluate(e=>{
   const d=e.querySelector('[data-flow="description"]'),t=e.querySelector('[data-flow="technologies"]');
   if(!d||!t)return false;
   const db=d.getBBox(),tb=t.getBBox();return db.y+db.height+6>tb.y;
  });
  if(overlap)failures.push(`${path.relative(root,file)}: description overlaps technology metadata`);
 }
 await svgPage.goto('file://'+path.join(root,'assets/profile/hero/hero-dark.svg'));
 await svgPage.emulateMedia({reducedMotion:'reduce'});
 const reduced=await svgPage.locator('.orbit,.breathe,.signal,.enter').evaluateAll(es=>es.every(e=>getComputedStyle(e).animationName==='none'));
 if(!reduced)failures.push('Reduced-motion animations remained active');
 await svgPage.emulateMedia({reducedMotion:'no-preference'});
 const moving=await svgPage.locator('.orbit').evaluate(e=>getComputedStyle(e).animationName);
 if(moving==='none')failures.push('Ambient SVG motion is missing');
 // The static composition must retain text and geometry if all optional animation CSS disappears.
 await svgPage.locator('style').evaluateAll(es=>es.forEach(e=>e.remove()));
 const fallback=await svgPage.locator('svg').evaluate(e=>({text:e.querySelectorAll('text').length,paths:e.querySelectorAll('path').length,visible:[...e.querySelectorAll('text')].every(n=>getComputedStyle(n).opacity!=='0')}));
 if(!fallback.visible||fallback.paths<10)failures.push('Static SVG fallback missing');
 await svgPage.screenshot({path:path.join(qa,'hero-static-fallback.png')});
 await fs.writeFile(path.join(qa,'visual-report.json'),JSON.stringify({method:'GitHub GFM API + production GitHub CSS with local asset substitution; no publication. Known native heading IDs are emulated because the API omits page permalinks.',productionHeadingAnchors,results,svgFiles:svgFiles.length,reducedMotion:reduced,ambientAnimation:moving,staticFallback:fallback,failures},null,2));
 console.log(JSON.stringify({cases:results,svgFiles:svgFiles.length,reducedMotion:reduced,failures},null,2));
 if(failures.length)process.exitCode=1;
}finally{await browser.close();}
