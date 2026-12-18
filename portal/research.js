'use strict';
const id=x=>document.getElementById(x),make=(tag,text,cls)=>{let e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e;};
const pct=n=>(100*n).toFixed(2)+'%',fmt=n=>n.toLocaleString('en-US');
const displayNames={logistic:'Complaints + age',graph_logistic:'Combined',graph_boosting:'Combined trees',hist_gradient_boosting:'Counts + age trees',graph_local_symptoms:'Combined + symptoms'};
const base='https://github.com/saitejaranga-research/automotive-defect-intelligence';
function bars(target,data,max,format){
 const box=id(target);box.replaceChildren();
 data.forEach(([label,value,selected])=>{const r=make('div',undefined,'bar-row'),track=make('div',undefined,'track'),bar=make('div',undefined,'bar'+(selected?' selected':''));track.setAttribute('aria-hidden','true');bar.style.width=(value/max*100)+'%';track.append(bar);r.append(make('span',label),track,make('strong',format(value)));box.append(r)});
}
function link(label,url){const a=make('a',label);a.href=url;return a;}
async function init(){
 const [r,s]=await Promise.all([fetch('research/experiments.json'),fetch('research/status.json')]);if(!r.ok||!s.ok)throw Error('Missing research evidence');
 const data=await r.json(),status=await s.json();
 function renderRuns(){
 const filter=id('run-filter').value,box=id('runs');box.replaceChildren();
 data.runs.filter(r=>filter==='all'||r.conclusion===filter).forEach(r=>{
  const tr=make('tr');const cell=make('td');cell.append(link('#'+r.number,r.html_url));tr.append(cell,make('td',r.note),make('td',r.conclusion==='success'?'Succeeded':'Failed',r.conclusion==='success'?'run-pass':'run-fail'));
  const evidence=make('td');evidence.append(link('Code',base+'/commit/'+r.sha));if(r.artifact){evidence.append(document.createTextNode(' · '),link('Archive',base+'/blob/main/evidence/'+(r.number===13?'run-13/run13.zip':'historical/run-'+r.number+'.zip')));}
  tr.append(evidence);box.append(tr);
 });
 }
 function renderVariants(){
 const key=id('variant-metric').value,ap=key.endsWith('_ap');
 bars('variant-chart',data.models.map(m=>[displayNames[m.key]||m.name,m[key],m.key==='graph_logistic']).sort((a,b)=>b[1]-a[1]),ap?.08:1,ap?pct:n=>n.toFixed(3));
 }
 id('run-filter').addEventListener('change',renderRuns);id('variant-metric').addEventListener('change',renderVariants);renderRuns();renderVariants();
 const bootstrap=data.reports['9']['uncertainty.json'].paired_cluster_bootstrap;
 id('clusters').textContent=fmt(bootstrap.clusters);id('replicates').textContent=fmt(bootstrap.replicates);
 const ci=a=>a.map(v=>(v*100).toFixed(2)).join(' to ');
 id('ci-logistic').textContent=ci(bootstrap.ap_difference_ci95.logistic);id('ci-history').textContent=ci(bootstrap.ap_difference_ci95.history_only);
 const years=data.reports['3']['linkage.json'].complaints_by_year;
 bars('year-chart',Object.entries(years).map(([y,v])=>[y,v.eligible,false]),Math.max(...Object.values(years).map(v=>v.eligible)),fmt);
 const labels={historical_evidence:'Historical evidence',audit_packet:'Audit kit',independent_review:'Independent review',prospective_pipeline:'Prospective pipeline',prospective_custody:'Private archive custody',prospective_outcomes:'Prospective outcomes',release:'Versioned release',manuscript:'Manuscript'};
 for(const [k,label] of Object.entries(labels)){const tr=make('tr');tr.append(make('td',label),make('td',status[k]));id('readiness-table').append(tr)}
}
init().catch(e=>{console.error(e);id('runs').textContent='Research evidence could not be loaded. See GitHub for the source record.'});
