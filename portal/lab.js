'use strict';
const C=window.ADILabCore,$=id=>document.getElementById(id);
const N=n=>n==null?'—':n.toLocaleString('en-US');
const P=n=>n==null?'—':(n*100).toFixed(2)+'%';
const F=n=>n==null?'—':n.toFixed(3);
const S=n=>n==null?'—':n.toFixed(6);
const el=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;};
const labels=['Complaints · 30 days','Complaints · 90 days','Complaints · 180 days','Complaints · 365 days','Complaint growth','Model age (years)','Prior component history','Prior vehicle history','Recent component history','Recent vehicle history'];
const defaults=[2,4,7,12,1,6,2,5,1,3];
const modes=['replay','scenario','csv'];
let mode='replay',modelData,replay,manifest,historicalRows,activeRun,ready=false;
const archiveExpected='94386b603f021e000fc16a6c57b885d30a8330436f22a11a293fd93a6b138569';
function setError(message){$('run-error').textContent=message||'';$('run-error').hidden=!message;}
function download(name,type,content){const a=el('a');const url=URL.createObjectURL(new Blob([content],{type}));a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),500);}
function metric(value,label){const card=el('div',undefined,'lab-metric');card.append(el('strong',value),el('span',label));return card;}
function option(select,value,label){select.append(new Option(label,value));}
function rowsTable(id,rows){const box=$(id);box.replaceChildren();for(const row of rows){const tr=el('tr');for(const x of row){const td=el('td');if(x instanceof Node)td.append(x);else td.textContent=x;tr.append(td);}box.append(tr);}}
function status(text,cls){const n=$('load-state');n.textContent=text;n.className='lab-status '+(cls||'');}
async function fetched(name){const r=await fetch('lab/'+name);if(!r.ok)throw Error('Could not load '+name);return r;}
async function sha(bytes){if(!crypto.subtle)throw Error('A secure HTTPS browser is required for checksum verification');const b=await crypto.subtle.digest('SHA-256',bytes);return [...new Uint8Array(b)].map(v=>v.toString(16).padStart(2,'0')).join('');}
function decode(buf){return JSON.parse(new TextDecoder().decode(buf));}
let revision=0;
function invalidate(){
  revision++;
  activeRun=null;
  $('result').hidden=true;
  $('result-empty').hidden=false;
  $('rank-body').replaceChildren();
  $('contributions').replaceChildren();
  setError('');
}
for(const event of ['input','change'])document.querySelector('.lab-controls').addEventListener(event,invalidate);
function selectMode(next){
 if(mode!==next)invalidate();
 $('baseline').hidden=next!=='replay';
 mode=next;for(const m of modes){$('tab-'+m).setAttribute('aria-selected',String(m===next));$('tab-'+m).tabIndex=m===next?0:-1;$('panel-'+m).hidden=m!==next;}
 $('budget-field').hidden=next==='scenario';setError('');
}
for(const m of modes){$('tab-'+m).addEventListener('click',()=>selectMode(m));
 $('tab-'+m).addEventListener('keydown',e=>{if(!['ArrowLeft','ArrowRight','Home','End'].includes(e.key))return;e.preventDefault();const i=modes.indexOf(m);const next=e.key==='Home'?modes[0]:e.key==='End'?modes.at(-1):modes[(i+(e.key==='ArrowRight'?1:2))%3];selectMode(next);$('tab-'+next).focus();});}
function makeScenario(){
 const box=$('scenario-fields');C.FEATURES.forEach((f,i)=>{const label=el('label',labels[i],'lab-field');const v=el('input');v.type='number';v.id='feature-'+i;v.value=defaults[i];v.step=i===4?'0.5':'1';if(i===4)v.readOnly=true;if(i!==4&&i!==5)v.min='0';label.append(v);box.append(label);v.addEventListener('input',updateGrowth);});
}
function updateGrowth(){const a=Number($('feature-0').value),b=Number($('feature-1').value);$('feature-4').value=a-(b-a)/2;}
$('reset-scenario').addEventListener('click',()=>{invalidate();defaults.forEach((v,i)=>$('feature-'+i).value=v);updateGrowth();});
$('download-template').addEventListener('click',()=>download('ADI_historical_feature_template.csv','text/csv',['cutoff_month',...C.FEATURES,'target_180d'].join(',')+'\n'));
$('download-example').addEventListener('click',()=>{if(!ready)return;const header=['cutoff_month',...C.FEATURES,'target_180d'];const sample=[];for(let y=2021;y<=2025;y++){const group=historicalRows.filter(r=>r.month.startsWith(String(y)));sample.push(...group.filter(r=>r.label===0).slice(0,4),...group.filter(r=>r.label===1).slice(0,1));}download('ADI_historical_example.csv','text/csv',[header.join(','),...sample.map(r=>[r.month,...r.x,r.label].join(','))].join('\n')+'\n');});
$('csv-file').addEventListener('change',()=>{const f=$('csv-file').files[0];$('csv-note').textContent=f?f.name+' · '+N(f.size)+' bytes. Processed locally.':'Your file is read locally, not uploaded or retained.';$('run-csv').disabled=!ready||!f;});
function selectedNames(){const val=$('model').value;return val==='all'?Object.keys(modelData.models).sort((a,b)=>['graph_logistic','logistic','history_only'].indexOf(a)-['graph_logistic','logistic','history_only'].indexOf(b)):[val];}
function replaySelection(){const y=$('year').value,m=$('month').value;return historicalRows.filter(r=>(y==='all'||r.month.startsWith(y))&&(m==='all'||r.month.endsWith(m)));}
function updateSelection(){
 if(!ready)return;const rs=replaySelection(),n=rs.reduce((s,r)=>s+r.label,0);$('sample-note').textContent=N(rs.length)+' sampled cohort-month observations · '+N(n)+' positive matches · '+N(new Set(rs.map(r=>r.month)).size)+' months.';
}
$('year').addEventListener('change',updateSelection);$('month').addEventListener('change',updateSelection);
function showBars(node,vals){node.replaceChildren();const max=Math.max(...vals.map(v=>v[1]??0),.000001);for(const [name,v] of vals){const row=el('div',undefined,'model-bar'),track=el('div',undefined,'track'),bar=el('div',undefined,'bar');bar.style.width=((v??0)/max*100)+'%';track.append(bar);row.append(el('span',name),track,el('strong',P(v)));node.append(row);}}
function head(cols){const tr=el('tr');cols.forEach(c=>tr.append(el('th',c)));$('model-head').replaceChildren(tr);}
function showRun(run){
 $('scenario-model-field').hidden=run.kind!=='Hypothetical scenario'||run.names.length===1;
 const selector=$('scenario-model');selector.replaceChildren();
 run.names.forEach(n=>option(selector,n,modelData.models[n].label));
 $('bar-caption').textContent='';
 activeRun=run;$('result-empty').hidden=true;$('result').hidden=false;setError('');$('run-kind').textContent=run.kind;$('run-title').textContent=run.title;$('run-subtitle').textContent=run.subtitle;
 const names=run.names,first=names[0],base=run.data[first];const labeled=base.metrics.positive!==null;
 const metricsBox=$('run-metrics');metricsBox.replaceChildren();
 if(run.kind==='Hypothetical scenario'){metricsBox.append(metric(N(names.length),'Models executed'),metric(S(base.scores[0]),modelData.models[first].label+' score'),metric('10','Features'),metric('No','Observed outcome'));}else{
 metricsBox.append(metric(N(run.rows.length),'Evaluated observations'),metric(N(base.metrics.positive),'Positive targets'),metric(P(base.metrics.prevalence),'Positive rate'),metric(N(base.budget.months),'Months'));}
 const body=$('model-body');body.replaceChildren();
 if(run.kind==='Hypothetical scenario'){
  head(['Model','Ranking score','Model logit']);
  for(const n of names){let d=C.detail(modelData.models[n],run.rows[0].x);const tr=el('tr',undefined,n==='graph_logistic'?'candidate':'');[modelData.models[n].label,S(d.score),F(d.logit)].forEach(v=>tr.append(el('td',v)));body.append(tr);}
  $('model-bars').replaceChildren();$('metric-explanation').textContent='Hypothetical inputs: no ground-truth target, average precision, ROC-AUC or alert-budget outcome is computed.';
 }else{
  head(['Frozen model','Avg. precision','ROC-AUC','Selected','Matches','Precision','Row recall']);
  for(const n of names){const v=run.data[n],tr=el('tr',undefined,n==='graph_logistic'?'candidate':'');[modelData.models[n].label,P(v.metrics.ap),F(v.metrics.auc),N(v.budget.selected),N(v.budget.hits),P(v.budget.precision),P(v.budget.row_recall)].forEach(s=>tr.append(el('td',s)));body.append(tr);}
  if(labeled)showBars($('model-bars'),names.map(n=>[modelData.models[n].label,run.data[n].metrics.ap]));else $('model-bars').replaceChildren();
  $('bar-caption').textContent=labeled?'Average precision · relative bar lengths':'';
  $('metric-explanation').textContent=labeled?'Average precision and ROC-AUC use the supplied labels. Review limits apply within each month, up to the available rows. Row recall measures the share of matched rows selected. A dash indicates an undefined metric.':'No target column supplied. Models scored and ranked your rows locally; outcome metrics are unavailable.';
 }
 $('export-inputs').hidden=run.kind==='Hypothetical scenario';
 $('rank-panel').hidden=run.kind==='Hypothetical scenario';
 const sel=$('rank-model');sel.replaceChildren();names.forEach(n=>option(sel,n,modelData.models[n].label));
 if(run.kind==='Hypothetical scenario')explain(0,first);else renderRank();
 $('result').focus({preventScroll:true});
 if(window.innerWidth<=850)$('result').scrollIntoView({block:'start'});
}
function explain(i,name){
 const row=activeRun.rows[i],m=modelData.models[name],d=C.detail(m,row.x);
 $('explain-subtitle').textContent=m.label+' · '+row.id+(row.month?' · '+row.month.slice(0,4)+'-'+row.month.slice(4):'');
 $('explain-summary').replaceChildren(metric(S(d.score),'Ranking score'),metric(F(d.logit),'Total logit'),metric(F(d.intercept),'Intercept'));
 const sorted=[...d.terms].sort((a,b)=>Math.abs(b.contribution)-Math.abs(a.contribution));const max=Math.max(1e-8,...sorted.map(x=>Math.abs(x.contribution)));
 const box=$('contributions');box.replaceChildren();
 for(const t of sorted){const r=el('div',undefined,'contrib-row'),track=el('div',undefined,'contrib-track'),bar=el('div',undefined,'contrib-bar '+(t.contribution>=0?'positive':'negative'));
 const size=Math.abs(t.contribution)/max*49;bar.style.width=size+'%';bar.style.left=(t.contribution>=0?50:50-size)+'%';track.append(bar);
 const label=el('span',labels[C.FEATURES.indexOf(t.feature)]+' ('+N(t.value)+')');r.append(label,track,el('strong',(t.contribution>=0?'+':'')+F(t.contribution)));box.append(r);}
}
$('scenario-model').addEventListener('change',()=>{if(activeRun)explain(0,$('scenario-model').value);});
function renderRank(){
 const name=$('rank-model').value,run=activeRun,scores=run.data[name].scores;
 const b=run.data[name].budget;
 const sorted=b.indices.slice().sort((a,b)=>scores[b]-scores[a]||a-b).slice(0,12),box=$('rank-body');
 const ties=b.tied_months?' Equal scores crossed the limit in '+N(b.tied_months)+' month(s). File order breaks ties.'+(b.hit_range?' Possible matches across all selections: '+b.hit_range.join('–')+'.':''):'';
 $('rank-note').textContent='Showing the highest '+sorted.length+' of '+N(b.selected)+' selections at up to '+run.budget+' per month.'+ties;box.replaceChildren();
 for(const i of sorted){const r=run.rows[i],tr=el('tr');tr.append(el('td',r.id),el('td',r.month.slice(0,4)+'-'+r.month.slice(4)),el('td',N(b.ranks[i])),el('td',S(scores[i])),el('td',r.label===1?'Matched':r.label===0?'No match':'Unlabeled',r.label===1?'yes':'no'));
 const last=el('td'),explainButton=el('button','Explain','row-explain');explainButton.type='button';explainButton.addEventListener('click',()=>{explain(i,name);$('explain-panel').scrollIntoView({block:'nearest'});});last.append(explainButton);tr.append(last);box.append(tr);}
 if(sorted.length)explain(sorted[0],name);
}
$('rank-model').addEventListener('change',renderRank);
function execute(rows,kind,title,subtitle,limit){
 if(!ready)throw Error('Waiting for verification');const names=selectedNames();const data=C.evaluate(rows,modelData.models,names,limit);
 showRun({kind,title,subtitle,rows,names,data,budget:limit,created_utc:new Date().toISOString()});
}
function safeRun(fn){invalidate();try{fn();}catch(e){setError(e.message);}}
$('baseline').addEventListener('click',()=>{
  $('year').value='all';$('month').value='all';$('model').value='all';$('budget').value='10';
  updateSelection();$('run-replay').click();
});
$('run-replay').addEventListener('click',()=>safeRun(()=>execute(replaySelection(),'Historical replay','Historical replay results','Sample-specific metrics · 180-day matched recall label · no model retraining',Number($('budget').value))));
$('run-scenario').addEventListener('click',()=>safeRun(()=>{
 const x=C.FEATURES.map((f,i)=>{const v=$('feature-'+i).value;if(v.trim()==='')throw Error('Complete all feature fields');return Number(v);});C.validate(x);
 execute([{id:'Hypothetical scenario',month:'',x,label:null}],'Hypothetical scenario','Scenario score comparison','User-entered illustrative values · not a real vehicle or measured finding',1);
}));
$('run-csv').addEventListener('click',async()=>{invalidate();const current=revision;try{const f=$('csv-file').files[0];if(!f)throw Error('Select a CSV');if(f.size>8*1024*1024)throw Error('CSV exceeds 8 MB');const text=await f.text();if(current!==revision)return;const rows=C.parseCSV(text);execute(rows,'Local CSV','Custom dataset results','Local feature dataset · '+(rows[0].label===null?'unlabeled':'user-supplied labels')+' · no file uploaded',Number($('budget').value));}catch(e){if(current===revision)setError(e.message);}});
$('export-json').addEventListener('click',()=>{if(!activeRun)return;const r=activeRun,models={};for(const n of r.names){const v=r.data[n];models[n]={label:modelData.models[n].label,joblib_sha256:modelData.models[n].joblib_sha256,...v.metrics,budget:r.kind==='Hypothetical scenario'?null:{...v.budget,indices:undefined,ranks:undefined}};}
 const result={type:r.kind,created_utc:r.created_utc,frozen_archive_sha256:modelData.archive_sha256,replay_sha256:r.kind==='Historical replay'?manifest.replay_sha256:null,replay_source_sha256:r.kind==='Historical replay'?replay.source_sha256:null,configuration:{models:r.names,tie_rule:'input order',n:r.rows.length,months:[...new Set(r.rows.map(v=>v.month).filter(Boolean))],budget_per_month:r.kind==='Hypothetical scenario'?null:r.budget},models,interpretation:r.subtitle};
 if(r.kind==='Hypothetical scenario')result.scenario={features:Object.fromEntries(C.FEATURES.map((f,i)=>[f,r.rows[0].x[i]])),scores:Object.fromEntries(r.names.map(n=>[n,C.detail(modelData.models[n],r.rows[0].x)]))};
 download('ADI_experiment_report.json','application/json',JSON.stringify(result,null,2)+'\n');
});
$('export-inputs').addEventListener('click',()=>{
 const r=activeRun;
 if(!r||r.kind==='Hypothetical scenario')return;
 const labeled=r.rows[0].label!==null;
 const lines=[['cutoff_month',...C.FEATURES,...(labeled?['target_180d']:[])].join(',')];
 for(const row of r.rows)lines.push([row.month,...row.x,...(labeled?[row.label]:[])].join(','));
 download('ADI_experiment_inputs.csv','text/csv',lines.join('\n')+'\n');
});
$('export-csv').addEventListener('click',()=>{if(!activeRun)return;const r=activeRun;const scenario=r.kind==='Hypothetical scenario';
 const lines=[['sample_id','cutoff_month',...C.FEATURES,'target_180d',...r.names.flatMap(n=>scenario?[n+'_score']:[n+'_score',n+'_rank_in_month',n+'_selected'])].join(',')];
 r.rows.forEach((v,i)=>lines.push([v.id,v.month,...v.x,v.label??'',...r.names.flatMap(n=>{
  const d=r.data[n],rank=d.budget.ranks[i];
  return scenario?[d.scores[i]]:[d.scores[i],rank,Number(rank<=r.budget)];
 })].join(',')));download('ADI_experiment_scores.csv','text/csv',lines.join('\n')+'\n');});
function renderExplorer(){
 const year=$('explorer-year').value,cat=$('component').value,groups=new Map();
 for(const r of replay.components){if(year!=='all'&&String(r.year)!==year)continue;if(cat!=='all'&&r.component!==cat)continue;const v=groups.get(r.component)||[0,0];v[0]+=r.observations;v[1]+=r.positive;groups.set(r.component,v);}
 rowsTable('component-body',[...groups.entries()].sort((a,b)=>b[1][0]-a[1][0]).map(([k,v])=>[k,N(v[0]),N(v[1])+' · '+P(v[1]/v[0])]));
 const years=new Map();for(const r of replay.components){
  const y=String(r.year);
  if((year==='all'||year===y)&&(cat==='all'||cat===r.component))years.set(y,(years.get(y)||0)+r.observations);
 }
 const max=Math.max(...years.values()),box=$('year-bars');box.replaceChildren();
 for(const [y,n] of years){const row=el('div',undefined,'model-bar'),track=el('div',undefined,'track'),bar=el('div',undefined,'bar');bar.style.width=(n/max*100)+'%';track.append(bar);row.append(el('span',y),track,el('strong',N(n)));box.append(row);}
}
$('explorer-year').addEventListener('change',renderExplorer);$('component').addEventListener('change',renderExplorer);
async function init(){
 makeScenario();selectMode('replay');
 try{
  const manifestBytes=await (await fetched('manifest.json')).arrayBuffer();
  if(await sha(manifestBytes)!=='a1a02ff29e3b05f3976d2a457f71593f9ff317b6e6cc09c3952e670a3a151b10')throw Error('Replay manifest checksum mismatch');
  manifest=decode(manifestBytes);
  const modelBytes=await (await fetched('models.json')).arrayBuffer();
  if(await sha(modelBytes)!==manifest.models_sha256)throw Error('Frozen parameter export checksum mismatch');
  modelData=decode(modelBytes);if(modelData.archive_sha256!==archiveExpected||manifest.archive_sha256!==archiveExpected||JSON.stringify(modelData.features)!==JSON.stringify(C.FEATURES))throw Error('Frozen model provenance mismatch');
  for(const [key,label] of Object.entries(modelLabels))modelData.models[key].label=label;
  if(typeof DecompressionStream==='undefined')throw Error('Use a current Chrome, Safari or Firefox version to open the compressed historical replay sample');
  const replayResponse=await fetched('replay.json.gz'),packed=await replayResponse.arrayBuffer();
  // Some CDNs send the asset as Content-Encoding: gzip. Browsers then expose decoded bytes.
  const bytes=new Uint8Array(packed);
  let raw=packed;
  if(bytes[0]===31&&bytes[1]===139){
    if(await sha(packed)!==manifest.replay_gzip_sha256)throw Error('Compressed sample checksum mismatch');
    const stream=new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'));
    raw=await new Response(stream).arrayBuffer();
  }
  if(await sha(raw)!==manifest.replay_sha256)throw Error('Historical sample checksum mismatch');
  replay=decode(raw);if(replay.rows.length!==manifest.sample_size||replay.archive_sha256!==archiveExpected)throw Error('Historical sample structure mismatch');
  let maxDelta=0;for(const p of modelData.parity)for(const [n,v] of Object.entries(p.scores))maxDelta=Math.max(maxDelta,Math.abs(C.detail(modelData.models[n],p.features).score-v));
  if(maxDelta>1e-10)throw Error('Frozen model browser parity failed');
  historicalRows=replay.rows.map((r,i)=>({id:'S-'+String(i+1).padStart(5,'0'),month:String(r[0]),x:r.slice(1,-1),label:r.at(-1)}));
  const positives=historicalRows.reduce((sum,row)=>sum+row.label,0);
  if(positives!==manifest.sample_positive||historicalRows.length!==30000)throw Error('Sample totals differ');
  for(const [key,reference] of Object.entries(manifest.reference_sample_metrics)){
    const measure=C.metrics(historicalRows.map(r=>r.label),historicalRows.map(r=>C.detail(modelData.models[key],r.x).score));
    if(Math.abs(measure.ap-reference.ap)>1e-8||Math.abs(measure.auc-reference.auc)>1e-8)throw Error('Reference metrics differ');
  }
  const revision=replay.same_source_bytes_as_run13?'exact original source bytes':'later, revised NHTSA source bytes';
  const date=Object.values(replay.source_retrieved_utc)[0].slice(0,10);
  status('Verified model scores, average precision and ROC-AUC on '+N(replay.sample_size)+' historical replay rows · '+date+' snapshot · '+revision+'.','verified');
  $('hero-models').textContent=N(Object.keys(modelData.models).length);$('hero-sample').textContent=N(replay.sample_size);
  $('model-hash').textContent=modelData.archive_sha256;$('snapshot-status').textContent=date+' · '+revision;$('replay-hash').textContent=manifest.replay_sha256;
  $('population-note').textContent=N(replay.population)+' eligible cohort-month observations ('+N(replay.population_positive)+' matched targets) in the '+date+' replay snapshot. Original run #13: '+N(replay.run13_population)+' observations. Category counts are aggregate; no sample row identifies a vehicle.';
  if(manifest.lab_workflow_run_id)$('lab-workflow').href='https://github.com/saitejaranga-research/automotive-defect-intelligence/actions/runs/'+manifest.lab_workflow_run_id;
  for(let y=2021;y<=2025;y++){option($('year'),String(y),String(y));option($('explorer-year'),String(y),String(y));}
  for(let m=1;m<=12;m++)option($('month'),String(m).padStart(2,'0'),new Date(2021,m-1,1).toLocaleString('en-US',{month:'long'}));
  [...new Set(replay.components.map(r=>r.component))].sort().forEach(c=>option($('component'),c,c));
  ready=true;for(const k of ['baseline','run-replay','run-scenario','download-example'])$(k).disabled=false;$('run-csv').disabled=!$('csv-file').files[0];
  updateSelection();renderExplorer();
 }catch(e){status('Evidence unavailable or failed verification: '+e.message,'error');$('result-empty').querySelector('p').textContent='The lab will not run on unverified evidence. See the research record and source repository.';console.error(e);}
}

const modelLabels={graph_logistic:'Combined',logistic:'Complaints + age',history_only:'History only'};
const archiveHeaders=['Ranking','Avg. precision','Matching rows','Review precision','Campaigns','Coverage','New campaigns'];
async function initArchive(){
 const response=await fetch('evidence.json');
 if(!response.ok)throw Error('Could not load archived results');
 const bytes=await response.arrayBuffer();
 if(await sha(bytes)!=='341c217bd61b5fca6dc9833de19a0119e6c0c3746be175037977117985fff0fc')throw Error('Archived totals failed checksum verification');
 const evidence=decode(bytes);
 if(evidence.archive_sha256!==archiveExpected)throw Error('Archive mismatch');
 const limits=[100,500,1000];
 const comparisons=limits.map(limit=>C.compareArchive(evidence,limit));
 const limit=$('archive-limit'),box=$('archive-summary');
 function render(){
  const index=limits.indexOf(Number(limit.value));
  const {compare,positive_delta:h,campaign_delta:c}=comparisons[index];
  const describe=v=>N(Math.abs(v))+(v<0?' fewer':' more');
  const title=el('h3',describe(h)+' matching rows · '+describe(c)+' campaigns');
  const sub=el('p','Adding recall history to complaints and model age at '+N(compare[0].alerts)+' reviews per ranking over 60 months.','subtle');
  const wrap=el('div',undefined,'table-wrap'),table=el('table'),head=el('thead'),tr=el('tr'),tbody=el('tbody');
  archiveHeaders.forEach(s=>tr.append(el('th',s)));head.append(tr);
  for(const r of compare){
   const row=el('tr');
   for(const x of [modelLabels[r.key],P(r.ap),N(r.positive_alerts),P(r.precision),N(r.detected_campaigns),P(r.campaign_coverage),N(r.additional_campaigns)])row.append(el('td',x));
   tbody.append(row);
  }
  table.append(head,tbody);wrap.append(table);
  const note=el('p','New campaigns count IDs added when the monthly limit rises from '+N(limits[index-1]||0)+' to '+N(limits[index])+'. Each ID counts once across the entire period.','subtle');
  box.replaceChildren(title,sub,wrap,note);
 }
 $('archive-download').addEventListener('click',()=>{
  const csv=[['run','reviews_per_month','model','ap','reviews','matching_rows','precision','eligible_campaigns','campaigns','coverage','additional_campaigns']];
  for(const {limit,compare} of comparisons)for(const r of compare)
   csv.push([13,limit,r.key,r.ap,r.alerts,r.positive_alerts,r.precision,r.eligible_campaigns,r.detected_campaigns,r.campaign_coverage,r.additional_campaigns]);
  download('ADI_run13_campaigns.csv','text/csv',csv.map(row=>row.join(',')).join('\n')+'\n');
 });
 limit.addEventListener('change',render);render();
 limit.disabled=$('archive-download').disabled=false;
}
initArchive().catch(e=>{$('archive-summary').textContent='Full study unavailable. '+e.message;});
init();
