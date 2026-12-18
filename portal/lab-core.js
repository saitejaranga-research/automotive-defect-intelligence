/* ADI lab: deterministic local math, no network or storage. */
(function(root){
'use strict';
const FEATURES=['count30','count90','count180','count365','growth','model_age','prior_component_campaign_date_pairs','prior_vehicle_campaign_date_pairs','recent_component_campaign_date_pairs','recent_vehicle_campaign_date_pairs'];
function detail(model,x){
  if(!model||!Array.isArray(x)||x.length!==FEATURES.length) throw Error('Invalid model or feature vector');
  let z=model.intercept;
  const terms=model.columns.map((c,i)=>{
    const scaled=Math.fround(Math.fround(Math.fround(x[c])-model.mean[i])/model.scale[i]);
    const contribution=scaled*model.coef[i];z+=contribution;
    return {feature:FEATURES[c],value:x[c],standardized:scaled,coefficient:model.coef[i],contribution};
  });
  const score=z>=0?1/(1+Math.exp(-z)):Math.exp(z)/(1+Math.exp(z));
  if(!Number.isFinite(score))throw Error('Non-finite model score');
  return {score,logit:z,intercept:model.intercept,terms};
}
function order(scores){return scores.map((s,i)=>i).sort((a,b)=>scores[b]-scores[a]||a-b);}
function metrics(labels,scores){
  if(labels.length!==scores.length||!labels.length)throw Error('No aligned outcome data');
  const positives=labels.reduce((a,b)=>a+b,0),negatives=labels.length-positives;
  if(scores.some(v=>!Number.isFinite(v))||labels.some(v=>v!==0&&v!==1))throw Error("Invalid score or outcome");
  const sorted=order(scores);let tp=0,fp=0,ap=0,roc=0;
  for(let i=0;i<sorted.length;){
    const score=scores[sorted[i]];let pp=0,nn=0,j=i;
    while(j<sorted.length&&scores[sorted[j]]===score){if(labels[sorted[j]]===1)pp++;else nn++;j++;}
    tp+=pp;fp+=nn;
    if(positives)ap+=(pp/positives)*(tp/(tp+fp));
    roc+=nn*(tp-pp/2);i=j;
  }
  return {n:labels.length,positive:positives,prevalence:positives/labels.length,
          ap:positives?ap:null,auc:positives&&negatives?roc/(positives*negatives):null};
}
function budget(rows,scores,limit){
  if(!Number.isInteger(limit)||limit<1)throw Error('Invalid monthly budget');
  const groups=new Map();
  rows.forEach((r,i)=>{if(!groups.has(r.month))groups.set(r.month,[]);groups.get(r.month).push(i);});
  const selected=[],ranks=new Array(rows.length);
  let tiedMonths=0,lower=0,upper=0;
  for(const ix of groups.values()){
    ix.sort((a,b)=>scores[b]-scores[a]||a-b);
    ix.forEach((idx,i)=>{ranks[idx]=i+1;});
    const cut=Math.min(limit,ix.length);
    selected.push(...ix.slice(0,cut));
    const boundary=scores[ix[cut-1]];
    let above=0,slots=0,positiveTies=0,totalTies=0;
    for(const idx of ix){
      if(scores[idx]>boundary){above+=rows[idx].label;slots++;}
      else if(scores[idx]===boundary){positiveTies+=rows[idx].label;totalTies++;}
      else break;
    }
    const free=cut-slots;
    if(totalTies>free)tiedMonths++;
    lower+=above+Math.max(0,free-(totalTies-positiveTies));
    upper+=above+Math.min(free,positiveTies);
  }
  const labeled=rows.every(r=>r.label===0||r.label===1);
  let hits=null,positive=null;
  if(labeled){hits=selected.reduce((sum,i)=>sum+rows[i].label,0);positive=rows.reduce((sum,r)=>sum+r.label,0);}
  return {selected:selected.length,hits,precision:labeled&&selected.length?hits/selected.length:null,
    row_recall:labeled&&positive?hits/positive:null,indices:selected,ranks,tied_months:tiedMonths,hit_range:labeled?[lower,upper]:null,months:groups.size};
}
function validate(x){
  if(!Array.isArray(x)||x.length!==10||x.some(v=>!Number.isFinite(v)))throw Error('Ten finite numeric features required');
  const counts=[0,1,2,3,6,7,8,9];
  if(counts.some(i=>!Number.isInteger(x[i])||x[i]<0||x[i]>100000000))throw Error('Counts must be nonnegative integers');
  if(!(x[0]<=x[1]&&x[1]<=x[2]&&x[2]<=x[3]&&x[3]>0))throw Error('Complaint counts must be cumulative and the 365-day count positive');
  if(Math.abs(x[4]-(x[0]-(x[1]-x[0])/2))>1e-6)throw Error('Growth must equal count30 − (count90 − count30)/2');
  if(!Number.isInteger(x[5])||x[5]<-15||x[5]>140)throw Error('Model age must be an integer in the historical range');
  if(x[6]>x[7]||x[8]>x[9]||x[8]>x[6]||x[9]>x[7])throw Error('Recent and component-history counts must not exceed their corresponding totals');
  if(x[6]-x[8]>x[7]-x[9])throw Error('Older component history cannot exceed older vehicle history');
  return x;
}
// Strict numeric CSV: no arbitrary text, identity columns, or formula interpretation.
function parseCSV(text){
  const clean=text.replace(/^\uFEFF/,'').trim();
  if(!clean)throw Error('Empty CSV');
  const lines=clean.split(/\r?\n/);
  if(lines.length<2||lines.length>30001)throw Error('CSV must contain 1–30,000 data rows');
  const header=lines.shift().split(',').map(s=>s.trim().replace(/^"|"$/g,''));
  const allowed=['cutoff_month',...FEATURES,'target_180d'];
  if(new Set(header).size!==header.length||header.some(h=>!allowed.includes(h))||!allowed.slice(0,-1).every(h=>header.includes(h)))
    throw Error('Use the provided template: cutoff_month and ten feature columns, with optional target_180d. No identifiers or extra fields.');
  const ix=Object.fromEntries(header.map((h,i)=>[h,i]));
  const hasLabel=header.includes('target_180d');
  return lines.map((line,i)=>{
    const cells=line.split(',').map(s=>s.trim().replace(/^"|"$/g,''));
    if(cells.length!==header.length||cells.some(s=>!s||!/^[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?$/.test(s)))throw Error('Row '+(i+2)+': numeric values required');
    const month=cells[ix.cutoff_month];
    if(!/^202[1-5](0[1-9]|1[0-2])$/.test(month))throw Error('Row '+(i+2)+': cutoff_month must be YYYYMM within 2021–2025');
    const x=FEATURES.map(f=>Number(cells[ix[f]]));
    try{validate(x);}catch(e){throw Error('Row '+(i+2)+': '+e.message);}
    const label=hasLabel?Number(cells[ix.target_180d]):null;
    if(hasLabel&&label!==0&&label!==1)throw Error('Row '+(i+2)+': target_180d must be 0 or 1');
    return {id:'CSV-'+String(i+1).padStart(5,'0'),month,x,label};
  });
}
function evaluate(rows,models,names,limit){
  if(!rows.length)throw Error('No rows selected');
  const labeled=rows.every(r=>r.label===0||r.label===1);
  const labels=labeled?rows.map(r=>r.label):null;
  const result={};
  for(const name of names){
    const scores=rows.map(r=>detail(models[name],r.x).score);
    result[name]={scores,metrics:labeled?metrics(labels,scores):{n:rows.length,positive:null,prevalence:null,ap:null,auc:null},budget:budget(rows,scores,limit)};
  }
  return result;
}
// Derive paired differences from the complete historical cohort, never from sampled IDs.
function compareArchive(evidence,limit){
  const models=evidence.freeze.models;
  const compare=['graph_logistic','logistic'].map(key=>{
    const test=models[key].test,b=test.monthly_budget[limit];
    if(!b||b.alerts!==limit*60||b.eligible_campaigns!==1312||
       Math.abs(b.precision-b.positive_alerts/b.alerts)>1e-12||
       Math.abs(b.campaign_coverage-b.detected_campaigns/b.eligible_campaigns)>1e-12)
      throw Error('Historical review totals failed validation');
    const previous=test.monthly_budget[{500:100,1000:500}[limit]];
    return {key,ap:test.ap,...b,additional_campaigns:b.detected_campaigns-(previous?.detected_campaigns||0)};
  });
  const [a,b]=compare;
  return {limit,compare,positive_delta:a.positive_alerts-b.positive_alerts,campaign_delta:a.detected_campaigns-b.detected_campaigns};
}
const api={compareArchive,FEATURES,detail,metrics,budget,validate,parseCSV,evaluate,order};
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.ADILabCore=api;
})(typeof globalThis!=='undefined'?globalThis:this);
