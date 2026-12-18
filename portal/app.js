'use strict';
const models=[['graph_logistic','Combined'],['history_only','History only'],['logistic','Complaints + age'],['graph_boosting','Combined trees'],['hist_gradient_boosting','Counts + age trees'],['count_90d','90-day count']];
const el=id=>document.getElementById(id);
const number=n=>n.toLocaleString('en-US');
const percent=n=>(100*n).toFixed(2)+'%';
const decimal=n=>n.toFixed(3);
const create=(tag,text,cls)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e;};
function barChart(id,values,max,format){
 const box=el(id);box.replaceChildren();
 for(const [key,label,value] of values){
  const row=create('div',undefined,'bar-row');row.append(create('span',label));
  const track=create('div',undefined,'track'),bar=create('div',undefined,'bar'+(key==='graph_logistic'?' selected':''));
  track.setAttribute('aria-hidden','true');bar.style.width=Math.min(100,value/max*100)+'%';track.append(bar);row.append(track,create('strong',format(value)));box.append(row);
 }
}
function buildTable(target,headers,rows){
 const t=create('table'),thead=create('thead'),h=create('tr');headers.forEach(x=>h.append(create('th',x)));thead.append(h);t.append(thead);
 const body=create('tbody');rows.forEach(row=>{const r=create('tr');row.forEach(x=>{const td=create('td');if(x instanceof HTMLElement)td.append(x);else td.textContent=x;r.append(td)});body.append(r)});t.append(body);target.replaceChildren(t);
}
async function init(){
 const response=await fetch('evidence.json');if(!response.ok)throw Error('Evidence unavailable');const data=await response.json(),f=data.freeze,m=f.models;
 const n=f.splits[2];el('top-ap').textContent=percent(m.graph_logistic.test.ap);el('top-auc').textContent=decimal(m.graph_logistic.test.auc);el('prevalence').textContent=percent(n.positive/n.n);
 el('metrics').replaceChildren();
 const raw=Object.values(data.raw_row_counts).reduce((a,b)=>a+b,0),obs=f.splits.reduce((a,b)=>a+b.n,0);
 for(const [value,label] of [[number(raw),'Raw archive rows'],[number(obs),'Monthly model observations'],[number(n.n),'Historical test observations'],[number(m.graph_logistic.test.monthly_budget['100'].eligible_campaigns),'Eligible test campaigns']]){
  const card=create('article',undefined,'metric');card.append(create('strong',value),create('span',label));el('metrics').append(card);
 }
 function renderPeriod(){
  const p=el('period').value;
  barChart('ap-chart',models.map(([k,l])=>[k,l,m[k][p].ap]).sort((a,b)=>b[2]-a[2]),0.08,percent);
  barChart('auc-chart',models.map(([k,l])=>[k,l,m[k][p].auc]).sort((a,b)=>b[2]-a[2]),1,decimal);
 }
 function renderBudget(){
  const b=el('budget').value;
  const values=models.map(([k,l])=>[k,l,m[k].test.monthly_budget[b]]);
  barChart('precision-chart',values.map(([k,l,v])=>[k,l,v.precision]).sort((a,b)=>b[2]-a[2]),0.15,percent);
  barChart('coverage-chart',values.map(([k,l,v])=>[k,l,v.campaign_coverage]).sort((a,b)=>b[2]-a[2]),1,percent);
  el('budget-table').replaceChildren();
  values.forEach(([k,l,v])=>{const row=create('tr',undefined,k==='graph_logistic'?'candidate':'');[l,number(v.positive_alerts)+' / '+number(v.alerts),percent(v.precision),number(v.detected_campaigns)+' / '+number(v.eligible_campaigns),String(v.median_earliest_lead_days)].forEach(x=>row.append(create('td',x)));el('budget-table').append(row)});
 }
 el('period').addEventListener('change',renderPeriod);el('budget').addEventListener('change',renderBudget);renderPeriod();renderBudget();
 f.splits.forEach(s=>{const span=create('span');span.style.width=(100*s.n/obs)+'%';el('split-chart').append(span)});el('split-chart').setAttribute('aria-hidden','true');
 buildTable(el('split-table'),['Period','Observations','Positive','Positive rate'],f.splits.map((s,i)=>[['Training · Jan 2010–Jun 2018','Validation · Jan 2019–Jun 2020','Test · 2021–2025'][i],number(s.n),number(s.positive),percent(s.positive/s.n)]));
 el('archive-hash').textContent=data.archive_sha256;
 buildTable(el('sources'),['Archive','Rows','SHA-256'],Object.entries(data.raw_row_counts).map(([key,count])=>{const a=create('a',key.replace('.zip',''));a.href=data.manifest[key].url;const hash=create('code',data.manifest[key].sha256,'hash');return[a,number(count),hash]}));
}
init().catch(err=>{console.error(err);el('metrics').textContent='Verified evidence could not be loaded. Please use the evidence download or GitHub source.'});
