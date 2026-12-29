const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('fs');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_BIN,headless:true});
 try{
 const p=await browser.newPage({viewport:{width:1366,height:940}});p.setDefaultTimeout(8000);
 const overflow=[];const root='http://127.0.0.1:8212/',errors=[];
 p.on('pageerror',e=>{console.error(e.message);errors.push(e.message)});p.on('console',m=>{if(m.type()==='error')console.error(m.text())});
 const read=id=>p.locator('#'+id).innerText(),sel=(id,v)=>p.selectOption('#'+id,v),click=id=>p.click('#'+id);
 const down=async(id)=>{const [f]=await Promise.all([p.waitForEvent('download'),click(id)]);return fs.readFileSync(await f.path(),'utf8')};
 const fit=async()=>{for(const w of [320,350,390,421,768,951,1040,1041,1181,1366]){
   await p.setViewportSize({width:w,height:932});
   assert.equal(await p.evaluate(()=>document.querySelector(".brand").getBoundingClientRect().bottom<=document.querySelector(".repo").getBoundingClientRect().top),false,"Header links must share a row at "+w);
   const header=await p.evaluate(()=>{
    const logo=document.querySelector('.brand .mark'), name=document.querySelector('.brand span'), repo=document.querySelector('.repo');
    return logo.naturalWidth===584 && logo.naturalHeight===224 &&
     name.getBoundingClientRect().right<=repo.getBoundingClientRect().left &&
     (window.innerWidth<=530 || document.querySelector('nav').getBoundingClientRect().height<32) &&
     name.offsetHeight<=2*parseFloat(getComputedStyle(name).lineHeight)+1;
   });
   if(!header)console.log("Header widths",await p.evaluate(()=>[...document.querySelectorAll("header a,header span,header img,header nav")].map(x=>x.tagName+":"+[x.offsetLeft,x.offsetWidth,x.offsetHeight].join(",")).join(" ")));
   assert.ok(header,'ADI logo and two-line name must fit at '+w+' on '+p.url());
   const width=await p.evaluate(()=>document.documentElement.scrollWidth);
   if(width>w)console.log('overflow',p.url(),w,width,await p.evaluate(()=>[...document.querySelectorAll('body *')].filter(x=>x.getBoundingClientRect().right>innerWidth&&!x.closest('.table-wrap')).slice(0,7).map(x=>x.id||x.className)));
   if(width>w)overflow.push([p.url(),w,width]);
 }};
 for(const [file,selector] of [['index.html','#budget-table tr'],['research.html','#runs tr'],['lab.html','.verified']]){
  await p.goto(root+file);await p.waitForSelector(selector);
  await p.getByRole('img',{name:'ADI',exact:true}).evaluate(img=>img.decode());
  const icons=await p.locator('link[rel="icon"],link[rel="apple-touch-icon"]').evaluateAll(links=>links.map(link=>link.href));
  assert.deepEqual(icons,[root+'favicon.ico?v=2',root+'favicon.svg?v=2',root+'apple-touch-icon.png?v=2']);
  for(const url of icons)await p.evaluate(async src=>{const icon=new Image();icon.src=src;await icon.decode();},url);
  await fit();
 }

 assert.match(await read('archive-summary'),/1,060 more matching rows · 104 fewer campaigns/);
 await sel('archive-limit','100');assert.match(await read('archive-summary'),/2 more campaigns/);
 await sel('archive-limit','1000');assert.match(await read('archive-summary'),/87 fewer campaigns/);
 assert.equal((await down('archive-download')).trim().split('\n').length,7);
 await click('baseline');console.log(await read('model-body'));
 await fit();
 await sel('rank-model','logistic');assert.match(await read('rank-note'),/31–33/);
 await p.locator('#rank-body button').nth(2).click();assert.match(await read('explain-subtitle'),/Complaints \+ age/);
 let r=JSON.parse(await down('export-json'));assert.equal(r.models.logistic.budget.selected,600);assert.equal(r.models.logistic.budget.hits,32);
 const csv=(await down('export-csv')).trim().split('\n');assert.equal(csv.length,30001);
 const pos=csv[0].split(',').indexOf('logistic_selected');assert.equal(csv.filter(row=>row.split(',')[pos]==='1').length,600);
 await sel('year','2024');assert.ok(await p.isHidden('#result'));await sel('month','03');await sel('budget','5');await click('run-replay');assert.equal(await p.locator('#rank-body tr').count(),5);
 const inputs=await down('export-inputs');assert.equal(inputs.trim().split('\n').length,501);
 await click('tab-scenario');assert.ok(await p.isHidden('#result'));await click('run-scenario');await sel('scenario-model','history_only');assert.equal(await p.locator('.contrib-row').count(),4);
 r=JSON.parse(await down('export-json'));assert.equal(r.models.logistic.budget,null);assert.equal(r.configuration.months.length,0);
 await p.fill('#feature-0','30');await click('run-scenario');assert.match(await read('run-error'),/cumulative/);assert.ok(await p.isHidden('#result'));await click('reset-scenario');await fit();
 await click('tab-csv');let example=await down('download-example');let template=await down('download-template');assert.ok(example.startsWith(template));
 let sent=[];p.on('request',q=>{if(q.url().startsWith('http'))sent.push(q.url())});
 const submit=async(text)=>{await p.setInputFiles('#csv-file',{name:'example.csv',mimeType:'text/csv',buffer:Buffer.from(text)});await click('run-csv');};
 await submit(inputs);await p.waitForSelector('#result');assert.equal(await p.locator('#rank-body tr').count(),5);
 await submit(example);await p.waitForSelector('#result');assert.equal((await p.locator('#run-metrics strong').first().innerText()),'25');
 await submit(example.trim().split('\n').map(l=>l.slice(0,l.lastIndexOf(','))).join('\n'));await p.waitForSelector('#result');assert.match(await read('metric-explanation'),/No target/);await fit();
 await submit('vin,'+example);await p.waitForSelector('#run-error');assert.ok(await p.isHidden('#result'));assert.deepEqual(sent,[]);
 await sel('explorer-year','2022');await sel('component','AIR BAGS');assert.equal(await p.locator('#year-bars .model-bar').count(),1);
 assert.equal(await p.locator('#component-body tr').count(),1);assert.deepEqual(errors,[]);
 await p.route('**/replay.json.gz',route=>route.fulfill({body:require('node:zlib').gunzipSync(fs.readFileSync('portal/lab/replay.json.gz'))}));await p.reload();await p.waitForSelector('.verified');
 await p.route('**/models.json',route=>route.fulfill({body:'{}'}));await p.reload();await p.waitForSelector('#load-state.error');assert.ok(await p.isDisabled('#run-replay'));
 assert.deepEqual(overflow,[]);console.log('Browser tests complete');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
